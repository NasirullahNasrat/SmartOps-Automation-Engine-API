"""
Custom exception handler for consistent API error responses.
"""
import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler that returns structured error responses.

    Returns:
        Response with consistent format:
        {
            "error": True,
            "detail": "Human-readable message",
            "code": "ERROR_CODE",
            "fields": { ... }  # optional, for validation errors
        }
    """
    response = exception_handler(exc, context)

    if response is not None:
        errors = response.data
        detail = _extract_detail(errors)
        code = _extract_code(exc)

        response.data = {
            "error": True,
            "detail": detail,
            "code": code,
        }

        # Include field-level errors for validation failures
        if hasattr(exc, "get_codes") and response.status_code == status.HTTP_400_BAD_REQUEST:
            response.data["fields"] = _extract_field_errors(errors)

        logger.warning(
            "API Exception: %s | %s | %s",
            code,
            detail,
            str(context.get("view", "")),
        )
    else:
        # Unhandled exceptions — log and return 500
        logger.exception("Unhandled exception: %s", exc)
        response = Response(
            {
                "error": True,
                "detail": "An unexpected error occurred.",
                "code": "INTERNAL_SERVER_ERROR",
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    return response


def _extract_detail(errors):
    """Extract a human-readable detail message from DRF errors."""
    if isinstance(errors, dict):
        # Try common keys
        for key in ("detail", "message", "non_field_errors"):
            if key in errors:
                val = errors[key]
                if isinstance(val, list):
                    return str(val[0]) if val else str(val)
                return str(val)
        # Return first error value
        first_key = next(iter(errors))
        first_val = errors[first_key]
        if isinstance(first_val, list):
            return str(first_val[0])
        return str(first_val)
    if isinstance(errors, list):
        return str(errors[0]) if errors else "Validation error"
    return str(errors)


def _extract_code(exc):
    """Extract a machine-readable error code."""
    default_codes = {
        400: "VALIDATION_ERROR",
        401: "UNAUTHORIZED",
        403: "FORBIDDEN",
        404: "NOT_FOUND",
        405: "METHOD_NOT_ALLOWED",
        409: "CONFLICT",
        429: "TOO_MANY_REQUESTS",
        500: "INTERNAL_SERVER_ERROR",
    }
    status_code = getattr(exc, "status_code", None) or getattr(
        getattr(exc, "response", None), "status_code", 500
    )
    return default_codes.get(status_code, "UNKNOWN_ERROR")


def _extract_field_errors(errors):
    """Extract field-level validation errors."""
    fields = {}
    if isinstance(errors, dict):
        for key, value in errors.items():
            if key in ("detail", "non_field_errors"):
                continue
            if isinstance(value, list):
                fields[key] = [str(v) for v in value]
            else:
                fields[key] = str(value)
    return fields
