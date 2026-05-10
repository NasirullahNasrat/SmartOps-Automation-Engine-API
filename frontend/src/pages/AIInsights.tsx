import { useState } from 'react'
import { Brain, Send, Sparkles, AlertTriangle, Mail } from 'lucide-react'
import { analyzeMessage, summarizeEmail } from '../services/api'
import type { AnalysisResult, EmailSummary } from '../types'

const sentimentColors: Record<string, string> = {
  positive: 'text-green-600 bg-green-50 border-green-200',
  negative: 'text-red-600 bg-red-50 border-red-200',
  neutral: 'text-gray-600 bg-gray-50 border-gray-200',
  frustrated: 'text-orange-600 bg-orange-50 border-orange-200',
}

const urgencyColors: Record<string, string> = {
  low: 'text-gray-600 bg-gray-50 border-gray-200',
  medium: 'text-yellow-600 bg-yellow-50 border-yellow-200',
  high: 'text-orange-600 bg-orange-50 border-orange-200',
  critical: 'text-red-600 bg-red-50 border-red-200',
}

const priorityColors: Record<string, string> = {
  low: 'text-gray-600 bg-gray-50 border-gray-200',
  normal: 'text-blue-600 bg-blue-50 border-blue-200',
  high: 'text-orange-600 bg-orange-50 border-orange-200',
  critical: 'text-red-600 bg-red-50 border-red-200',
}

export default function AIInsights() {
  const [activeTab, setActiveTab] = useState<'analyze' | 'email'>('analyze')

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">AI Insights</h1>
        <p className="text-gray-500 mt-1">Leverage AI to analyze messages and summarize emails</p>
      </div>

      {/* Tabs */}
      <div className="flex gap-1 p-1 bg-gray-100 rounded-lg w-fit">
        <button
          onClick={() => setActiveTab('analyze')}
          className={`flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
            activeTab === 'analyze'
              ? 'bg-white text-gray-900 shadow-sm'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          <Brain className="w-4 h-4" />
          Message Analysis
        </button>
        <button
          onClick={() => setActiveTab('email')}
          className={`flex items-center gap-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
            activeTab === 'email'
              ? 'bg-white text-gray-900 shadow-sm'
              : 'text-gray-500 hover:text-gray-700'
          }`}
        >
          <Mail className="w-4 h-4" />
          Email Summarizer
        </button>
      </div>

      {activeTab === 'analyze' ? <MessageAnalyzer /> : <EmailSummarizer />}
    </div>
  )
}

function MessageAnalyzer() {
  const [message, setMessage] = useState('')
  const [result, setResult] = useState<AnalysisResult | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleAnalyze = async () => {
    if (!message.trim()) return
    setLoading(true)
    setError(null)
    try {
      const res = await analyzeMessage(message)
      setResult(res)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Analysis failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      {/* Input */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Analyze a Message</h2>
        <textarea
          value={message}
          onChange={(e) => setMessage(e.target.value)}
          placeholder="Enter a customer message, support ticket, or any text to analyze..."
          rows={6}
          className="w-full px-4 py-3 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 resize-none"
        />
        <div className="flex items-center justify-between mt-3">
          <span className="text-xs text-gray-400">{message.length} / 10,000</span>
          <button
            onClick={handleAnalyze}
            disabled={loading || !message.trim()}
            className="flex items-center gap-2 px-4 py-2 text-sm font-medium text-white bg-primary-600 rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white" />
            ) : (
              <Send className="w-4 h-4" />
            )}
            {loading ? 'Analyzing...' : 'Analyze'}
          </button>
        </div>
        {error && (
          <div className="flex items-center gap-2 mt-3 p-3 text-red-700 bg-red-50 rounded-lg border border-red-200">
            <AlertTriangle className="w-4 h-4" />
            <span className="text-sm">{error}</span>
          </div>
        )}
      </div>

      {/* Results */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <div className="flex items-center gap-2 mb-4">
          <Sparkles className="w-5 h-5 text-primary-600" />
          <h2 className="text-lg font-semibold text-gray-900">Analysis Results</h2>
        </div>

        {!result ? (
          <div className="flex flex-col items-center justify-center h-64 text-gray-400">
            <Brain className="w-12 h-12 mb-3" />
            <p className="text-sm">Results will appear here</p>
          </div>
        ) : (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-3">
              <div>
                <p className="text-xs font-medium text-gray-500 mb-1">Sentiment</p>
                <span
                  className={`inline-flex px-2.5 py-1 rounded-full text-xs font-medium border capitalize ${
                    sentimentColors[result.sentiment] || 'text-gray-600 bg-gray-50'
                  }`}
                >
                  {result.sentiment}
                </span>
              </div>
              <div>
                <p className="text-xs font-medium text-gray-500 mb-1">Urgency</p>
                <span
                  className={`inline-flex px-2.5 py-1 rounded-full text-xs font-medium border capitalize ${
                    urgencyColors[result.urgency] || 'text-gray-600 bg-gray-50'
                  }`}
                >
                  {result.urgency}
                </span>
              </div>
              <div>
                <p className="text-xs font-medium text-gray-500 mb-1">Category</p>
                <span className="inline-flex px-2.5 py-1 rounded-full text-xs font-medium border text-gray-600 bg-gray-50 border-gray-200 capitalize">
                  {result.category.replace(/_/g, ' ')}
                </span>
              </div>
              <div>
                <p className="text-xs font-medium text-gray-500 mb-1">Confidence</p>
                <span className="inline-flex px-2.5 py-1 rounded-full text-xs font-medium border text-primary-600 bg-primary-50 border-primary-200">
                  {(result.confidence * 100).toFixed(0)}%
                </span>
              </div>
            </div>
            <div>
              <p className="text-xs font-medium text-gray-500 mb-1">Suggested Response</p>
              <div className="p-3 bg-gray-50 rounded-lg text-sm text-gray-700">
                {result.suggested_response || 'No suggestion available'}
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

function EmailSummarizer() {
  const [subject, setSubject] = useState('')
  const [body, setBody] = useState('')
  const [result, setResult] = useState<EmailSummary | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  const handleSummarize = async () => {
    if (!body.trim()) return
    setLoading(true)
    setError(null)
    try {
      const res = await summarizeEmail(subject, body)
      setResult(res)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Summarization failed')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
      {/* Input */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Summarize an Email</h2>
        <input
          type="text"
          value={subject}
          onChange={(e) => setSubject(e.target.value)}
          placeholder="Email subject (optional)"
          className="w-full px-4 py-2 text-sm border border-gray-300 rounded-lg mb-3 focus:ring-2 focus:ring-primary-500"
        />
        <textarea
          value={body}
          onChange={(e) => setBody(e.target.value)}
          placeholder="Paste the email body here..."
          rows={8}
          className="w-full px-4 py-3 text-sm border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-primary-500 resize-none"
        />
        <div className="flex items-center justify-between mt-3">
          <span className="text-xs text-gray-400">{body.length} / 50,000</span>
          <button
            onClick={handleSummarize}
            disabled={loading || !body.trim()}
            className="flex items-center gap-2 px-4 py-2 text-sm font-medium text-white bg-primary-600 rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white" />
            ) : (
              <Sparkles className="w-4 h-4" />
            )}
            {loading ? 'Summarizing...' : 'Summarize'}
          </button>
        </div>
        {error && (
          <div className="flex items-center gap-2 mt-3 p-3 text-red-700 bg-red-50 rounded-lg border border-red-200">
            <AlertTriangle className="w-4 h-4" />
            <span className="text-sm">{error}</span>
          </div>
        )}
      </div>

      {/* Results */}
      <div className="bg-white rounded-xl border border-gray-200 p-6">
        <div className="flex items-center gap-2 mb-4">
          <Sparkles className="w-5 h-5 text-primary-600" />
          <h2 className="text-lg font-semibold text-gray-900">Summary Results</h2>
        </div>

        {!result ? (
          <div className="flex flex-col items-center justify-center h-64 text-gray-400">
            <Mail className="w-12 h-12 mb-3" />
            <p className="text-sm">Summary will appear here</p>
          </div>
        ) : (
          <div className="space-y-4">
            <div>
              <p className="text-xs font-medium text-gray-500 mb-1">Subject</p>
              <p className="text-sm font-medium text-gray-900">{result.subject}</p>
            </div>
            <div>
              <p className="text-xs font-medium text-gray-500 mb-1">Priority</p>
              <span
                className={`inline-flex px-2.5 py-1 rounded-full text-xs font-medium border capitalize ${
                  priorityColors[result.priority] || 'text-gray-600 bg-gray-50'
                }`}
              >
                {result.priority}
              </span>
            </div>
            <div>
              <p className="text-xs font-medium text-gray-500 mb-1">Summary</p>
              <div className="p-3 bg-gray-50 rounded-lg text-sm text-gray-700">
                {result.summary}
              </div>
            </div>
            {result.extracted_tasks.length > 0 && (
              <div>
                <p className="text-xs font-medium text-gray-500 mb-1">Extracted Tasks</p>
                <ul className="space-y-1">
                  {result.extracted_tasks.map((task, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-gray-700">
                      <span className="text-primary-500 mt-0.5">•</span>
                      {task}
                    </li>
                  ))}
                </ul>
              </div>
            )}
            {result.key_points.length > 0 && (
              <div>
                <p className="text-xs font-medium text-gray-500 mb-1">Key Points</p>
                <div className="flex flex-wrap gap-2">
                  {result.key_points.map((point, i) => (
                    <span
                      key={i}
                      className="px-2.5 py-1 rounded-full text-xs font-medium bg-gray-100 text-gray-700"
                    >
                      {point}
                    </span>
                  ))}
                </div>
              </div>
            )}
            {result.suggested_labels.length > 0 && (
              <div>
                <p className="text-xs font-medium text-gray-500 mb-1">Labels</p>
                <div className="flex flex-wrap gap-2">
                  {result.suggested_labels.map((label, i) => (
                    <span
                      key={i}
                      className="px-2.5 py-1 rounded-full text-xs font-medium bg-primary-50 text-primary-700 border border-primary-200"
                    >
                      {label}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}
