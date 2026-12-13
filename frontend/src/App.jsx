
import { useState } from 'react'
import './App.css'

const MAX_LENGTH = 50000

const SAMPLE_EMAILS = [
  {
    id: 'phishing-1',
    name: 'Account Verification',
    category: 'Phishing example',
    type: 'phishing',
    text: `URGENT: Your bank account has been temporarily suspended.

We detected unusual activity on your account. Verify your login credentials immediately to restore access.

Visit http://192.168.1.10/verify and confirm your password.

Failure to respond may result in permanent account restrictions.`,
  },
  {
    id: 'phishing-2',
    name: 'Payment Alert',
    category: 'Phishing example',
    type: 'phishing',
    text: `FINAL NOTICE: Your payment is overdue.

Your account will be restricted unless you settle the outstanding invoice immediately.

Review your payment details at https://bit.ly/payment-review.

Please provide your account credentials to confirm the transaction.`,
  },
  {
    id: 'safe-1',
    name: 'Meeting Reminder',
    category: 'Safe example',
    type: 'safe',
    text: `Hello Team,

This is a reminder that our weekly project meeting is scheduled for tomorrow at 10:00 AM.

We will review the current progress and discuss the upcoming tasks.

Please bring your updates.

Regards,
Project Coordinator`,
  },
  {
    id: 'safe-2',
    name: 'Thank You Note',
    category: 'Safe example',
    type: 'safe',
    text: `Hello,

Thank you for attending today's workshop.

We appreciate your participation and the thoughtful questions you shared during the session.

The presentation materials will be shared with everyone shortly.

Best regards,
The Organising Team`,
  },
]

function App() {
  const [emailText, setEmailText] = useState('')
  const [selectedSample, setSelectedSample] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const handleAnalyze = async (event) => {
    event.preventDefault()

    if (!emailText.trim()) {
      setError('Please enter an email before starting the analysis.')
      setResult(null)
      return
    }

    setLoading(true)
    setError('')
    setResult(null)

    try {
      const response = await fetch('/api/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email_text: emailText,
        }),
      })

      const data = await response.json().catch(() => null)

      if (!response.ok) {
        throw new Error(
          typeof data?.detail === 'string'
            ? data.detail
            : `Server error (${response.status}). Please try again.`
        )
      }

      setResult(data)
    } catch (err) {
      setError(
        err instanceof TypeError
          ? 'Unable to connect to PhishGuard. Check whether the backend server is running.'
          : err.message || 'An unexpected error occurred. Please try again.'
      )
    } finally {
      setLoading(false)
    }
  }

  const handleSampleSelect = (sample) => {
    setEmailText(sample.text)
    setSelectedSample(sample.id)
    setError('')
    setResult(null)
  }

  const handleDownloadReport = () => {
    if (!result) return

    const generatedAt = new Date()

    const report = {
      report_version: '1.0',
      application: 'PhishGuard',
      generated_at: generatedAt.toISOString(),

      analysis: {
        prediction: result.prediction,
        phishing_score: result.phishing_score,
        phishing_score_percent: result.phishing_score_percent,
        score_note: result.score_note,
      },

      feature_summary: result.feature_summary,
      indicators: result.indicators,
      url_inspection: result.url_inspection ?? [],

      limitations: [
        'The phishing score is not a calibrated probability or guarantee.',
        'Detected indicators are heuristic signals, not proof of malicious activity.',
        'URL inspection does not perform live website verification.',
      ],
    }

    const json = JSON.stringify(report, null, 2)
    const blob = new Blob([json], {
      type: 'application/json;charset=utf-8',
    })

    const downloadUrl = URL.createObjectURL(blob)
    const link = document.createElement('a')

    link.href = downloadUrl
    link.download = `phishguard_report_${generatedAt
      .toISOString()
      .replace(/[:.]/g, '-')}.json`

    document.body.appendChild(link)
    link.click()
    link.remove()

    window.setTimeout(() => {
      URL.revokeObjectURL(downloadUrl)
    }, 1000)
  }


  const isPhishing = result?.prediction === 'Phishing'

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="/">
          <span className="brand-icon">P</span>
          <span>Phish<span className="brand-accent">Guard</span></span>
        </a>

        <div className="system-status">
          <span className="status-dot" />
          ML ENGINE
          <span className="status-active">ACTIVE</span>
        </div>
      </header>

      <main className="main-content">
        <section className="hero">
          <div className="eyebrow">
            <span className="eyebrow-line" />
            EMAIL THREAT DETECTION
          </div>

          <h1>
            Don't take the bait.
            <br />
            <span>Detect the threat.</span>
          </h1>

          <p className="hero-description">
            Analyze suspicious emails using machine learning and URL-based
            indicators. Identify potential threats before they reach you.
          </p>
        </section>

        <section className="workspace">
          <div className="section-heading">
            <div>
              <span className="section-number">01 / ANALYSIS</span>
              <h2>Inspect an email</h2>
            </div>
            <span className="input-limit">MAX {MAX_LENGTH.toLocaleString()} CHARACTERS</span>
          </div>

          <form onSubmit={handleAnalyze} className="analysis-form">
            <label htmlFor="email-input">EMAIL CONTENT</label>

            <div className="sample-library">
              <div className="sample-library-heading">
                <span className="result-label">QUICK TEST SAMPLES</span>
                <span>Choose an example to populate the editor</span>
            </div>

            <div className="sample-list">
              {SAMPLE_EMAILS.map((sample) => (
                <button
                  key={sample.id}
                  type="button"
                  className={`sample-button ${
                    selectedSample === sample.id ? 'sample-selected' : ''
                  }`}
                  onClick={() => handleSampleSelect(sample)}
                  aria-pressed={selectedSample === sample.id}
                  disabled={loading}
                >
                  <span className={`sample-type sample-${sample.type}`}>
                    {sample.category}
                  </span>
                  <strong>{sample.name}</strong>
                </button>
              ))}
            </div>
          </div>

            <textarea
              id="email-input"
              value={emailText}
              onChange={(event) => {
                setEmailText(event.target.value)
                setSelectedSample(null)
                setError('')
                setResult(null)
              }}
              disabled={loading}
              placeholder={`Paste the email content here...

Example:
Dear Customer,

Your account requires immediate verification. Please click the link below to continue...`}
              maxLength={MAX_LENGTH}
              spellCheck="false"
            />

            <div className="input-footer">
              <span>Paste the email body you want to inspect.</span>
              <span className={emailText.length >= MAX_LENGTH ? 'limit-reached' : ''}>
                {emailText.length.toLocaleString()} / {MAX_LENGTH.toLocaleString()}
              </span>
            </div>

            {error && (
              <div className="error-message" role="alert">
                <span>!</span>
                {error}
              </div>
            )}

            <button
              type="submit"
              className="analyze-button"
              disabled={loading || !emailText.trim()}
            >
              {loading ? (
                <>
                  <span className="spinner" />
                  Analyzing email...
                </>
              ) : (
                <>
                  Analyze email
                  <span className="button-arrow">→</span>
                </>
              )}
            </button>
          </form>
        </section>

        {result && (
          <section className="results-section" aria-live="polite">
            <div className="section-heading">
              <div>
                <span className="section-number">02 / RESULTS</span>
                <h2>Analysis report</h2>
              </div>

              <div className="section-heading-actions">
                <button
                  type="button"
                  className="report-download-button"
                  onClick={handleDownloadReport}
                >
                  <span aria-hidden="true">↓</span>
                  Download JSON
                </button>

                <span className="result-tag">ANALYSIS COMPLETE</span>
              </div>
            </div>


            <div className={`verdict-card ${isPhishing ? 'verdict-danger' : 'verdict-safe'}`}>
              <div>
                <span className="result-label">MODEL CLASSIFICATION</span>
                <h3>{result.prediction}</h3>
                <p>
                  {isPhishing
                    ? 'The model identified patterns associated with phishing or suspicious email content.'
                    : 'The model classified this email as safe based on the patterns it learned.'}
                </p>
              </div>
              <div className="verdict-symbol">
                {isPhishing ? '!' : '✓'}
              </div>
            </div>

            <div className="score-card">
              <div className="score-heading">
                <div>
                  <span className="result-label">PHISHING SCORE</span>
                  <p>Model-estimated score</p>
                </div>
                <strong>{result.phishing_score_percent.toFixed(2)}%</strong>
              </div>

              <div
                className="score-track"
                role="progressbar"
                aria-label="Phishing score"
                aria-valuenow={result.phishing_score_percent}
                aria-valuemin="0"
                aria-valuemax="100"
              >
                <div
                  className={`score-fill ${isPhishing ? 'fill-danger' : 'fill-safe'}`}
                  style={{ width: `${result.phishing_score_percent}%` }}
                />
              </div>

              <p className="score-note">{result.score_note}</p>
            </div>

            <div className="details-grid">
              <div className="detail-card">
                <span className="result-label">EMAIL LENGTH</span>
                <strong>{result.feature_summary.email_length.toLocaleString()}</strong>
                <span>Characters</span>
              </div>
              <div className="detail-card">
                <span className="result-label">WORD COUNT</span>
                <strong>{result.feature_summary.word_count.toLocaleString()}</strong>
                <span>Words</span>
              </div>
              <div className="detail-card">
                <span className="result-label">URLS FOUND</span>
                <strong>{result.feature_summary.url_count}</strong>
                <span>Extracted URLs</span>
              </div>
              <div className="detail-card">
                <span className="result-label">UNIQUE HOSTS</span>
                <strong>{result.feature_summary.unique_host_count}</strong>
                <span>Distinct URL hosts</span>
              </div>
            </div>

            <div className="indicators-card">
              <div className="indicators-heading">
                <div>
                  <span className="result-label">03 / THREAT INTELLIGENCE</span>
                  <h3>Detected indicators</h3>
                </div>
                <span className="indicator-count">
                  {result.indicators.length} {result.indicators.length === 1 ? 'ITEM' : 'ITEMS'}
                </span>
              </div>

              <div className="indicator-list">
                {result.indicators.map((indicator) => (
                  <div className="indicator-item" key={indicator.code}>
                    <span className="indicator-symbol">
                      {indicator.count > 0 ? '!' : '✓'}
                    </span>
                    <div className="indicator-copy">
                      <strong>{indicator.title}</strong>
                      <p>{indicator.description}</p>
                    </div>
                    <span className="indicator-value">{indicator.count}</span>
                  </div>
                ))}
              </div>
            </div>

            <div className="url-inspection-card">
              <div className="indicators-heading">
                <div>
                  <span className="result-label">
                    04 / URL ANALYSIS
                  </span>
                  <h3>Detailed URL inspection</h3>
                </div>
                <span className="indicator-count">
                  {(result.url_inspection ?? []).length} URLS
                </span>
              </div>

              {(result.url_inspection ?? []).length > 0 ? (
                <div className="url-list">
                  {result.url_inspection.map((url, index) => (
                    <div className="url-item" key={`${url.url}-${index}`}>
                      <div className="url-address">
                        <span>URL {index + 1}</span>
                        <code>{url.url}</code>
                      </div>

                      <div className="url-host">
                        <span>HOSTNAME</span>
                        <strong>{url.hostname || 'Unavailable'}</strong>
                      </div>

                      <div className="url-badges">
                        <span className={`url-badge ${url.uses_https ? 'badge-positive' : 'badge-warning'}`}>
                          {url.uses_https ? 'HTTPS' : 'NON-HTTPS'}
                        </span>

                        {url.is_ip_address && (
                          <span className="url-badge badge-warning">
                            IP ADDRESS
                          </span>
                        )}

                        {url.is_shortener && (
                          <span className="url-badge badge-warning">
                            URL SHORTENER
                          </span>
                        )}

                        {url.has_at_symbol && (
                          <span className="url-badge badge-warning">
                            @ SYMBOL
                          </span>
                        )}

                        {url.has_hyphenated_host && (
                          <span className="url-badge badge-warning">
                            HYPHENATED HOST
                          </span>
                        )}
                      </div>

                      <div className="url-findings">
                        <span>INSPECTION FINDINGS</span>

                        {url.findings?.length > 0 ? (
                          <ul>
                            {url.findings.map((finding, findingIndex) => (
                              <li key={findingIndex}>{finding}</li>
                            ))}
                          </ul>
                        ) : (
                          <p>No configured URL characteristics were detected.</p>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <p className="url-empty">
                  No URLs were extracted from this email.
                </p>
              )}
            </div>


            <p className="disclaimer">
              PhishGuard provides machine-learning-based assessments, not
              definitive security verdicts. Always verify suspicious links
              independently and exercise caution with unexpected emails.
            </p>
          </section>
        )}

        <footer className="footer">
          <span>PHISHGUARD © 2026</span>
          <span>BUILT FOR EMAIL SECURITY</span>
        </footer>
      </main>
    </div>
  )
}

export default App
