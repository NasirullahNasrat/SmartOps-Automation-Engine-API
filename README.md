# SmartOps Automation Engine

A production-ready Django backend system that automates business workflows such as user onboarding, notifications, and reporting.

## Screenshots

<div align="center">
  <img src="Pictures/frontend%201.png" alt="SmartOps Dashboard - Overview" width="90%" style="border-radius: 8px; margin-bottom: 12px;" />
  <br>
  <em>Dashboard Overview — workflow status distribution, daily trends, and recent events</em>
</div>

<br>

<div align="center">
  <img src="Pictures/frontend%202.png" alt="SmartOps Dashboard - Analytics" width="90%" style="border-radius: 8px; margin-bottom: 12px;" />
  <br>
  <em>Analytics & AI Insights — workflow analytics, timeline, and AI-powered recommendations</em>
</div>

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    Client (API Consumer)                  │
└────────────────────┬────────────────────────────────────┘
                     │ HTTP
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Django REST Framework (API Layer)            │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────────┐   │
│  │ Accounts  │  │Workflows │  │ Automation Engine    │   │
│  │ (Users)   │  │(Events)  │  │ (Trigger Workflows)  │   │
│  └──────────┘  └──────────┘  └──────────────────────┘   │
└────────────────────────┬────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         ▼               ▼               ▼
┌──────────────┐ ┌──────────────┐ ┌──────────────┐
│  PostgreSQL   │ │    Redis     │ │  Celery      │
│  (Database)   │ │  (Broker)    │ │  (Workers)   │
└──────────────┘ └──────────────┘ └──────┬───────┘
                                         │
                                         ▼
                              ┌──────────────────────┐
                              │  External Services    │
                              │  ┌──────┐ ┌────────┐ │
                              │  │Email │ │  SMS   │ │
                              │  │(SMTP)│ │(Twilio)│ │
                              │  └──────┘ └────────┘ │
                              │  ┌──────────────────┐│
                              │  │  Admin Notifier  ││
                              │  │ (Slack/Email)    ││
                              │  └──────────────────┘│
                              └──────────────────────┘
```

### Key Components

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **API Layer** | Django + DRF | RESTful endpoints for user management, workflow events, logs |
| **Database** | PostgreSQL | Persistent storage for users, events, and logs |
| **Task Queue** | Celery + Redis | Async execution of workflow steps |
| **Workflow Engine** | Custom Python | Orchestrates multi-step automation workflows |
| **Email** | SMTP (MailHog dev) | Welcome emails, notifications |
| **SMS** | Mock (Twilio-ready) | SMS notifications |
| **Admin Notifier** | Mock (Slack-ready) | Admin alerts on new registrations |

## Project Structure

```
smartops_automation_engine/
├── backend/
│   ├── backend/                  # Django project configuration
│   │   ├── __init__.py           # Celery app import
│   │   ├── settings.py           # Django settings (DB, Celery, DRF, etc.)
│   │   ├── celery_app.py         # Celery application configuration
│   │   ├── urls.py               # Root URL configuration
│   │   ├── wsgi.py               # WSGI entry point
│   │   └── exceptions.py         # Custom exception handler
│   ├── accounts/                 # User management app
│   │   ├── models.py             # Custom User model
│   │   ├── serializers.py        # Registration & profile serializers
│   │   ├── views.py              # Register & profile endpoints
│   │   ├── signals.py            # Auto-trigger onboarding on signup
│   │   ├── urls.py               # Account URL routes
│   │   ├── admin.py              # Admin interface config
│   │   └── apps.py               # App config (registers signals)
│   ├── workflows/                # Workflow tracking app
│   │   ├── models.py             # WorkflowEvent & AutomationLog models
│   │   ├── serializers.py        # Event & log serializers
│   │   ├── views.py              # List/filter events & logs
│   │   ├── urls.py               # Workflow URL routes
│   │   ├── admin.py              # Admin interface config
│   │   └── apps.py               # App config
│   ├── automation_engine/        # Core automation logic
│   │   ├── services.py           # Email, SMS, Admin notifier services
│   │   ├── workflow_engine.py    # Workflow orchestration engine
│   │   ├── tasks.py              # Celery async tasks
│   │   ├── views.py              # Trigger workflow endpoint
│   │   ├── urls.py               # Automation URL routes
│   │   └── apps.py               # App config
│   ├── tests/                    # Test suite
│   │   ├── test_accounts.py      # User model & registration tests
│   │   ├── test_workflows.py     # Workflow event & log tests
│   │   ├── test_workflow_engine.py # Workflow engine unit tests
│   │   └── test_automation_api.py # Trigger workflow API tests
│   ├── templates/                # Django templates (if needed)
│   ├── static/                   # Static files
│   ├── manage.py                 # Django management script
│   ├── pytest.ini                # Pytest configuration
│   ├── requirements.txt          # Python dependencies
│   └── .env.example              # Environment variables template
├── docker/
│   ├── Dockerfile                # Multi-stage Docker build
│   └── docker-compose.yml        # Full stack orchestration
└── README.md                     # This file
```

## Quick Start

### Prerequisites

- Python 3.12+
- PostgreSQL 16+ (or SQLite for development)
- Redis 7+ (for Celery)
- Docker & Docker Compose (optional, for containerized setup)

### Local Development Setup

1. **Clone the repository and navigate to the backend:**

```bash
cd smartops_automation_engine/backend
```

2. **Create and activate a virtual environment:**

```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate
```

3. **Install dependencies:**

```bash
pip install -r requirements.txt
```

4. **Configure environment variables:**

```bash
cp .env.example .env
# Edit .env with your settings (defaults work for local dev)
```

5. **Run database migrations:**

```bash
python manage.py migrate
```

6. **Create a superuser (admin):**

```bash
python manage.py createsuperuser
```

7. **Start Redis** (required for Celery):

```bash
# Using Docker:
docker run -d -p 6379:6379 redis:7-alpine
```

8. **Start the Celery worker** (in a separate terminal):

```bash
celery -A backend worker --loglevel=info
```

9. **Start the development server:**

```bash
python manage.py runserver
```

10. **Access the application:**

    - API: http://localhost:8000/api/
    - Admin: http://localhost:8000/admin/
    - Swagger docs: http://localhost:8000/api/docs/
    - ReDoc: http://localhost:8000/api/redoc/

### Docker Setup (Full Stack)

```bash
cd smartops_automation_engine/docker
docker-compose up --build
```

This starts: Django web app (port 8000), PostgreSQL, Redis, Celery worker, Celery Beat, and MailHog (port 8025 for web UI).

## API Endpoints

### Accounts

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `POST` | `/api/accounts/register/` | Register a new user | No |
| `GET` | `/api/accounts/profile/` | Get authenticated user's profile | Yes |

### Workflows

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `GET` | `/api/workflows/events/` | List workflow events (filterable) | Yes |
| `GET` | `/api/workflows/events/{event_id}/` | Get workflow event detail | Yes |
| `GET` | `/api/workflows/logs/` | List automation logs (filterable) | Yes |

### Automation

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| `POST` | `/api/automation/trigger/` | Manually trigger a workflow | Yes |

### Documentation

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/schema/` | OpenAPI schema (JSON) |
| `GET` | `/api/docs/` | Swagger UI |
| `GET` | `/api/redoc/` | ReDoc UI |

## Workflow Engine

### How It Works

1. **User registers** via `POST /api/accounts/register/`
2. A **Django signal** (`post_save`) fires and dispatches a **Celery task**
3. The Celery worker runs the **WorkflowEngine**, executing steps sequentially:
   - **Save data** — Confirm user data is persisted
   - **Send welcome email** — Via `EmailService` (SMTP/MailHog)
   - **Send SMS** — Via `SMSService` (mock/Twilio)
   - **Notify admin** — Via `AdminNotifier` (mock/Slack/email)
   - **Mark onboarded** — Update user record
4. Each step is **logged** as an `AutomationLog` entry
5. The `WorkflowEvent` is updated with the final status

### Error Handling & Retry

- **Per-step retry**: Each workflow step retries up to 3 times with exponential backoff (2s, 4s, 8s)
- **Task-level retry**: Celery tasks auto-retry on failure (3 retries, 60s delay)
- **Partial completion**: If some steps fail, the workflow is marked as `partially_completed`
- **Stale event cleanup**: A periodic task (`cleanup_stale_events`) marks events stuck in "running" for >1 hour as failed
- **Structured error responses**: All API errors return consistent JSON with `error`, `detail`, and `code` fields

### Triggering Workflows Manually

```bash
curl -X POST http://localhost:8000/api/automation/trigger/ \
  -H "Authorization: Basic $(echo -n 'username:password' | base64)" \
  -H "Content-Type: application/json" \
  -d '{
    "workflow_type": "notification",
    "target_user_id": 1,
    "payload": {
      "email_subject": "Monthly Report",
      "email_body": "Your report is ready.",
      "sms_message": "Report ready!",
      "notify_admin": true
    }
  }'
```

## Database Models

### User (custom)

| Field | Type | Description |
|-------|------|-------------|
| `user_id` | UUID (unique) | Public identifier exposed via API |
| `username` | CharField | Login username |
| `email` | EmailField | User email |
| `phone_number` | CharField | For SMS notifications |
| `company` | CharField | Organization name |
| `role` | ChoiceField | admin, manager, operator, viewer |
| `is_onboarded` | Boolean | Onboarding workflow completed |
| `email_verified` | Boolean | Email verified |
| `phone_verified` | Boolean | Phone verified |
| `metadata` | JSONField | Extensible data store |

### WorkflowEvent

| Field | Type | Description |
|-------|------|-------------|
| `event_id` | UUID (PK) | Unique event identifier |
| `workflow_type` | ChoiceField | user_onboarding, notification, reporting, custom |
| `status` | ChoiceField | pending, running, completed, failed, partially_completed |
| `triggered_by` | FK → User | Who triggered the workflow |
| `target_user` | FK → User | User the workflow is about |
| `transaction_id` | CharField (unique) | Correlation ID for all steps |
| `payload` | JSONField | Input data |
| `result` | JSONField | Output data |
| `error_message` | TextField | Error details if failed |

### AutomationLog

| Field | Type | Description |
|-------|------|-------------|
| `log_id` | UUID (PK) | Unique log identifier |
| `workflow_event` | FK → WorkflowEvent | Parent event |
| `action` | ChoiceField | send_email, send_sms, notify_admin, etc. |
| `log_level` | ChoiceField | info, warning, error, debug |
| `message` | TextField | Human-readable description |
| `details` | JSONField | Structured data |
| `success` | Boolean | Whether the action succeeded |
| `duration_ms` | Integer | Execution time in milliseconds |

## Testing

```bash
# Run all tests
cd backend
pytest

# Run with coverage report
pytest --cov=. --cov-report=term-missing

# Run specific test file
pytest tests/test_workflow_engine.py -v

# Run tests matching a keyword
pytest -k "onboarding"
```

## Deployment

### Production Checklist

1. **Security**:
   - Set `DJANGO_DEBUG=False`
   - Use a strong, unique `DJANGO_SECRET_KEY`
   - Configure `ALLOWED_HOSTS` with your domain
   - Enable HTTPS (use a reverse proxy like Nginx)
   - Set `CORS_ALLOWED_ORIGINS` to your frontend domain
   - Enable Sentry for error tracking (`SENTRY_DSN`)

2. **Database**:
   - Use PostgreSQL in production (set `DATABASE_URL`)
   - Run migrations with `python manage.py migrate`
   - Set up regular backups

3. **Celery**:
   - Use a managed Redis service (e.g., Redis Labs, AWS ElastiCache)
   - Run Celery workers as a systemd service or in Docker
   - Monitor Celery with Flower: `celery -A backend flower`

4. **Email**:
   - Configure a real SMTP provider (SendGrid, Mailgun, AWS SES)
   - Set `EMAIL_BACKEND` to `django.core.mail.backends.smtp.EmailBackend`

5. **SMS**:
   - Replace mock `SMSService` with Twilio or similar
   - Set `SMS_ACCOUNT_SID`, `SMS_AUTH_TOKEN`, `SMS_FROM_NUMBER`

### Docker Deployment

```bash
# Build and start all services
cd docker
docker-compose up -d --build

# View logs
docker-compose logs -f web worker

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Stop all services
docker-compose down
```

### Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `DJANGO_SECRET_KEY` | Yes | (dev key) | Django secret key |
| `DJANGO_DEBUG` | No | True | Debug mode |
| `DJANGO_ALLOWED_HOSTS` | No | localhost,127.0.0.1 | Allowed hostnames |
| `DATABASE_URL` | No | SQLite | PostgreSQL connection string |
| `CELERY_BROKER_URL` | No | redis://localhost:6379/0 | Redis URL |
| `CELERY_RESULT_BACKEND` | No | redis://localhost:6379/0 | Redis URL |
| `EMAIL_HOST` | No | localhost | SMTP host |
| `EMAIL_PORT` | No | 1025 | SMTP port |
| `SENTRY_DSN` | No | (empty) | Sentry error tracking |
| `LOG_LEVEL` | No | INFO | Logging level |

## License

MIT

---

<div align="center">
  <sub>Built with ❤️ by <strong>Nasirullah Nasrat</strong></sub>
  <br>
  <sub>SmartOps Automation Engine &copy; 2026</sub>
</div>
