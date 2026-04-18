import { useState, useCallback } from 'react'
import './App.css'

/* ─── Constants ────────────────────────────────────── */
const SYMPTOMS = [
  { id: 'fever', icon: '🌡️', label: 'Fever' },
  { id: 'cough', icon: '😷', label: 'Cough' },
  { id: 'headache', icon: '🤕', label: 'Headache' },
  { id: 'fatigue', icon: '😴', label: 'Fatigue' },
  { id: 'nausea', icon: '🤢', label: 'Nausea' },
  { id: 'vomiting', icon: '🤮', label: 'Vomiting' },
  { id: 'diarrhea', icon: '💧', label: 'Diarrhea' },
  { id: 'chest_pain', icon: '💔', label: 'Chest Pain' },
  { id: 'shortness_of_breath', icon: '😮‍💨', label: 'Shortness of Breath' },
  { id: 'dizziness', icon: '😵', label: 'Dizziness' },
  { id: 'sore_throat', icon: '🤒', label: 'Sore Throat' },
  { id: 'runny_nose', icon: '🤧', label: 'Runny Nose' },
  { id: 'body_ache', icon: '🦴', label: 'Body Ache' },
  { id: 'rash', icon: '🔴', label: 'Rash' },
  { id: 'loss_of_smell', icon: '👃', label: 'Loss of Smell' },
]

const PIPELINE_STEPS = [
  { icon: '🔧', label: 'Normalizing input' },
  { icon: '⚖️', label: 'Running triage' },
  { icon: '🔬', label: 'Detecting patterns' },
  { icon: '📊', label: 'Scoring uncertainty' },
  { icon: '🛡️', label: 'Safety firewall check' },
  { icon: '📚', label: 'RAG evidence retrieval' },
  { icon: '🤖', label: 'Running medical agents' },
  { icon: '✅', label: 'Safety validation' },
  { icon: '🌐', label: 'Generating response' },
]

const TABS = [
  { id: 'summary', icon: '📋', label: 'Summary' },
  { id: 'triage', icon: '⚖️', label: 'Triage' },
  { id: 'safety', icon: '🛡️', label: 'Safety' },
  { id: 'treatment', icon: '💊', label: 'Treatment' },
  { id: 'patterns', icon: '🔬', label: 'Patterns' },
  { id: 'intel', icon: '📊', label: 'Intelligence' },
  { id: 'followup', icon: '❓', label: 'Follow-up' },
  { id: 'trace', icon: '🔩', label: 'Trace' },
]

/* ─── Helpers ───────────────────────────────────────── */
const fmt = (v, d = 0) => (typeof v === 'number' ? (v * 100).toFixed(d) : '—')
const chip = (txt, color = 'teal') => (
  <span key={txt} className={`chip chip-${color}`}>{txt}</span>
)

/* ─── TagInput ──────────────────────────────────────── */
function TagInput({ values, onChange, placeholder }) {
  const [inp, setInp] = useState('')
  const add = (v) => { const t = v.trim(); if (t && !values.includes(t)) onChange([...values, t]); setInp('') }
  const remove = (t) => onChange(values.filter(x => x !== t))
  return (
    <div className="tags-wrap" onClick={e => e.currentTarget.querySelector('input')?.focus()}>
      {values.map(t => (
        <span key={t} className="tag">{t}
          <button className="tag-x" onClick={() => remove(t)}>×</button>
        </span>
      ))}
      <input className="tag-inp" value={inp} onChange={e => setInp(e.target.value)}
        onKeyDown={e => {
          if ((e.key === 'Enter' || e.key === ',') && inp.trim()) { e.preventDefault(); add(inp) }
          if (e.key === 'Backspace' && !inp && values.length) remove(values[values.length - 1])
        }}
        onBlur={() => inp.trim() && add(inp)}
        placeholder={values.length === 0 ? placeholder : ''} />
    </div>
  )
}

/* ─── ConfRing ──────────────────────────────────────── */
function ConfRing({ value, size = 52 }) {
  const r = (size - 8) / 2
  const circ = 2 * Math.PI * r
  const dash = circ * Math.min(value, 1)
  return (
    <div className="conf-ring" style={{ width: size, height: size }}>
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="rgba(255,255,255,0.07)" strokeWidth="3" />
        <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="#60d3bf" strokeWidth="3"
          strokeDasharray={`${dash} ${circ}`} strokeLinecap="round" />
      </svg>
      <div className="conf-ring-label" style={{ fontSize: size < 50 ? 10 : 12 }}>
        {Math.round((value || 0) * 100)}%
      </div>
    </div>
  )
}

/* ─── LoadingScreen ─────────────────────────────────── */
function LoadingScreen() {
  const [step, setStep] = useState(0)
  useState(() => {
    const id = setInterval(() => setStep(s => s < PIPELINE_STEPS.length - 1 ? s + 1 : s), 650)
    return () => clearInterval(id)
  })
  const prog = ((step + 1) / PIPELINE_STEPS.length) * 100
  return (
    <div className="load-screen">
      <div className="load-visual">
        <div className="load-ring1" /><div className="load-ring2" /><div className="load-ring3" />
        <div className="load-center">🩺</div>
      </div>
      <div style={{ textAlign: 'center' }}>
        <div className="load-title">Analyzing Patient Data</div>
        <div style={{ fontSize: 12, color: 'var(--tx-3)', marginTop: 4 }}>Running 9-stage AI pipeline…</div>
      </div>
      <div style={{ width: 260 }}>
        <div className="prog-bar-wrap"><div className="prog-bar" style={{ width: `${prog}%` }} /></div>
        <div className="load-steps">
          {PIPELINE_STEPS.map((s, i) => (
            <div key={i} className={`load-step ${i === step ? 'active' : i < step ? 'done' : ''}`}>
              <span className="load-step-dot" /> {s.icon} {s.label}
              {i < step && <span style={{ marginLeft: 'auto', fontSize: 11 }}>✓</span>}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

/* ─── SummaryTab ────────────────────────────────────── */
function SummaryTab({ data }) {
  const { triage, safety, translated_output } = data

  return (
    <>
      {/* Safety quick-status */}
      {safety && (
        <div className={`safety-banner ${safety.is_safe ? 'ok' : 'warn'}`}>
          {safety.is_safe
            ? '✓ Safety validation passed — no conflicts detected'
            : `⚠ ${safety.alerts?.length || 0} safety issue(s) detected — see Safety tab`}
        </div>
      )}

      {/* Clinical output */}
      <div className="card">
        <div className="card-head">
          <span className="card-head-icon">📋</span>
          <span className="card-head-title">Clinical Summary</span>
          <span className="card-head-badge" style={{ background: 'var(--teal-dim)', color: 'var(--teal)' }}>
            {triage?.normalized?.language?.toUpperCase() || 'EN'}
          </span>
        </div>
        <div className="card-body">
          <div className="output-text">{translated_output}</div>
        </div>
      </div>

      {/* Detected symptoms */}
      {triage?.normalized?.symptom_names?.length > 0 && (
        <div className="card">
          <div className="card-head">
            <span className="card-head-icon">🎯</span>
            <span className="card-head-title">Active Symptoms Detected</span>
            <span className="card-head-badge" style={{ background: 'var(--teal-dim)', color: 'var(--teal)' }}>
              {triage.normalized.symptom_names.length}
            </span>
          </div>
          <div className="card-body">
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 7 }}>
              {triage.normalized.symptom_names.map(s => {
                const sym = SYMPTOMS.find(x => x.id === s) || { icon: '•', label: s.replace(/_/g, ' ') }
                return (
                  <span key={s} style={{ padding: '4px 12px', background: 'var(--teal-dim)', border: '1px solid var(--border-active)', borderRadius: 'var(--r-full)', fontSize: 12, color: 'var(--teal)', fontWeight: 600 }}>
                    {sym.icon} {sym.label}
                  </span>
                )
              })}
            </div>
          </div>
        </div>
      )}

      {/* Triage differentials (if backend populates) */}
      {triage?.differentials?.diagnoses?.length > 0 && (
        <div className="card">
          <div className="card-head">
            <span className="card-head-icon">🧬</span>
            <span className="card-head-title">Differential Diagnoses</span>
            <span className="card-head-badge" style={{ background: 'rgba(192,132,252,0.1)', color: 'var(--purple)' }}>
              {triage.differentials.diagnoses.length}
            </span>
          </div>
          <div className="card-body">
            {triage.differentials.diagnoses.map((d, i) => (
              <div key={i} style={{ marginBottom: 10 }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 4 }}>
                  <span style={{ fontSize: 13, fontWeight: 600 }}>{i + 1}. {d.name}</span>
                  <span style={{ fontSize: 12, color: 'var(--teal)', fontWeight: 700 }}>{fmt(d.prob, 0)}%</span>
                </div>
                <div className="prog-bar-wrap">
                  <div className="prog-bar" style={{ width: `${fmt(d.prob, 0)}%`, background: i === 0 ? 'linear-gradient(90deg,var(--teal),var(--cyan))' : i === 1 ? 'var(--purple)' : 'var(--tx-3)' }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </>
  )
}

/* ─── TriageTab ─────────────────────────────────────── */
function TriageTab({ triage }) {
  const r = triage?.reasoning
  if (!r) return <div style={{ color: 'var(--tx-3)', fontSize: 13 }}>No reasoning data available.</div>

  return (
    <>
      {/* Core metrics */}
      <div className="metrics-grid" style={{ marginBottom: 16 }}>
        <div className="metric-tile">
          <div className="metric-tile-label">Ensemble Score</div>
          <div className="metric-tile-val" style={{ color: 'var(--teal)' }}>{fmt(r.ensemble_score, 0)}<span style={{ fontSize: 14 }}>%</span></div>
          <div className="metric-tile-sub">combined signal</div>
        </div>
        <div className="metric-tile">
          <div className="metric-tile-label">Uncertainty</div>
          <div className="metric-tile-val" style={{ color: (r.uncertainty_score || 0) > 0.5 ? 'var(--red)' : 'var(--green)' }}>{fmt(r.uncertainty_score, 0)}<span style={{ fontSize: 14 }}>%</span></div>
          <div className="metric-tile-sub">triage uncertainty</div>
        </div>
        <div className="metric-tile">
          <div className="metric-tile-label">Completeness</div>
          <div className="metric-tile-val" style={{ color: (r.data_completeness || 0) > 0.7 ? 'var(--green)' : 'var(--orange)' }}>{fmt(r.data_completeness, 0)}<span style={{ fontSize: 14 }}>%</span></div>
          <div className="metric-tile-sub">data quality</div>
        </div>
      </div>

      {/* Features detected */}
      {r.features_detected?.length > 0 && (
        <div className="card">
          <div className="card-head">
            <span className="card-head-icon">🔍</span>
            <span className="card-head-title">Features Detected</span>
            <span className="card-head-badge" style={{ background: 'var(--teal-dim)', color: 'var(--teal)' }}>{r.features_detected.length}</span>
          </div>
          <div className="card-body">
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
              {r.features_detected.map(f => chip(f.replace(/_/g, ' '), 'teal'))}
            </div>
          </div>
        </div>
      )}

      {/* Rules triggered */}
      {r.rules_triggered?.length > 0 && (
        <div className="card">
          <div className="card-head">
            <span className="card-head-icon">⚡</span>
            <span className="card-head-title">Rules Triggered</span>
            <span className="card-head-badge" style={{ background: 'rgba(248,113,113,0.1)', color: 'var(--red)' }}>{r.rules_triggered.length}</span>
          </div>
          <div className="card-body">
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
              {r.rules_triggered.map(rule => chip(rule, 'red'))}
            </div>
          </div>
        </div>
      )}

      {/* Risk domains */}
      {r.risk_domains?.length > 0 && (
        <div className="card">
          <div className="card-head">
            <span className="card-head-icon">🏥</span>
            <span className="card-head-title">Risk Domains</span>
          </div>
          <div className="card-body">
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
              {r.risk_domains.map(d => chip(d.replace(/_/g, ' '), 'orange'))}
            </div>
          </div>
        </div>
      )}

      {/* Safety rules triggered */}
      {r.safety_rules_triggered?.length > 0 && (
        <div className="card">
          <div className="card-head">
            <span className="card-head-icon">🛡️</span>
            <span className="card-head-title">Safety Rules Triggered</span>
          </div>
          <div className="card-body">
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
              {r.safety_rules_triggered.map(r => chip(r, 'red'))}
            </div>
          </div>
        </div>
      )}

      {/* Triage reasoning */}
      {r.triage_reasoning?.length > 0 && (
        <div className="card">
          <div className="card-head">
            <span className="card-head-icon">🗒️</span>
            <span className="card-head-title">Triage Reasoning</span>
          </div>
          <div className="card-body">
            <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
              {r.triage_reasoning.map((line, i) => (
                <div key={i} style={{ display: 'flex', gap: 8, fontSize: 13, color: 'var(--tx-2)', lineHeight: 1.5 }}>
                  <span style={{ color: 'var(--teal)', fontWeight: 700, flexShrink: 0 }}>{i + 1}.</span>
                  <span>{line}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* ML signal */}
      {r.ml_signal && Object.keys(r.ml_signal).length > 0 && (
        <div className="card">
          <div className="card-head">
            <span className="card-head-icon">🤖</span>
            <span className="card-head-title">ML Signal Breakdown</span>
          </div>
          <div className="card-body">
            <div className="metrics-grid">
              {Object.entries(r.ml_signal).map(([k, v]) => (
                <div className="metric-tile" key={k}>
                  <div className="metric-tile-label">{k.replace(/_/g, ' ')}</div>
                  <div className="metric-tile-val" style={{ color: 'var(--purple)' }}>{typeof v === 'number' ? (v * 100).toFixed(1) : v}<span style={{ fontSize: 12 }}>%</span></div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </>
  )
}

/* ─── SafetyTab ─────────────────────────────────────── */
function SafetyTab({ safety, firewall }) {
  const SEV_COLOR = { high: 'red', medium: 'orange', low: 'yellow' }
  return (
    <>
      {/* Overall status */}
      {safety && (
        <div className={`safety-banner ${safety.is_safe ? 'ok' : 'warn'}`} style={{ marginBottom: 16 }}>
          {safety.is_safe ? '✓ All safety checks passed' : `⚠ ${safety.alerts?.length || 0} safety alert(s) detected`}
        </div>
      )}

      {/* Individual alerts */}
      {safety?.alerts?.length > 0 && (
        <div className="card">
          <div className="card-head">
            <span className="card-head-icon">⚠️</span>
            <span className="card-head-title">Safety Alerts</span>
            <span className="card-head-badge" style={{ background: 'rgba(248,113,113,0.1)', color: 'var(--red)', marginLeft: 'auto', border: '1px solid rgba(248,113,113,0.25)', borderRadius: 'var(--r-full)', padding: '2px 10px', fontSize: 10, fontWeight: 700 }}>
              {safety.alerts.length}
            </span>
          </div>
          <div className="card-body">
            <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
              {safety.alerts.map((alert, i) => (
                <div key={i} style={{
                  padding: '12px 14px',
                  borderRadius: 'var(--r-md)',
                  background: `rgba(${alert.severity === 'high' ? '248,113,113' : alert.severity === 'medium' ? '251,146,60' : '250,204,21'},0.07)`,
                  border: `1px solid rgba(${alert.severity === 'high' ? '248,113,113' : alert.severity === 'medium' ? '251,146,60' : '250,204,21'},0.2)`,
                }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6 }}>
                    <span style={{ fontSize: 11, fontWeight: 800, textTransform: 'uppercase', letterSpacing: '0.8px', color: `var(--${SEV_COLOR[alert.severity] || 'orange'})` }}>
                      {alert.severity} severity
                    </span>
                  </div>
                  <div style={{ fontSize: 13, color: 'var(--tx-1)', fontWeight: 600, marginBottom: 6 }}>{alert.issue}</div>
                  {alert.affected_systems?.length > 0 && (
                    <div style={{ display: 'flex', gap: 5 }}>
                      <span style={{ fontSize: 11, color: 'var(--tx-3)' }}>Affects:</span>
                      {alert.affected_systems.map(s => (
                        <span key={s} style={{ fontSize: 10, padding: '1px 7px', background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border)', borderRadius: 'var(--r-full)', color: 'var(--tx-2)', fontWeight: 600 }}>
                          {s}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Firewall card */}
      {firewall && (
        <div className="card">
          <div className="card-head">
            <span className="card-head-icon">🔒</span>
            <span className="card-head-title">Safety Firewall Decision</span>
            <span className="card-head-badge" style={{
              background: firewall.cleared ? 'rgba(74,222,128,0.1)' : 'rgba(248,113,113,0.1)',
              color: firewall.cleared ? 'var(--green)' : 'var(--red)',
              border: `1px solid ${firewall.cleared ? 'rgba(74,222,128,0.25)' : 'rgba(248,113,113,0.25)'}`,
              borderRadius: 'var(--r-full)', padding: '2px 10px', fontSize: 10, fontWeight: 700, marginLeft: 'auto',
            }}>
              {firewall.action}
            </span>
          </div>
          <div className="card-body">
            <p style={{ fontSize: 13, color: 'var(--tx-2)', lineHeight: 1.6, marginBottom: 12 }}>{firewall.message}</p>
            {firewall.rule_triggered && (
              <div style={{ fontSize: 12, color: 'var(--tx-3)', marginBottom: 12 }}>
                Rule triggered: <strong style={{ color: 'var(--tx-2)' }}>{firewall.rule_triggered}</strong>
              </div>
            )}
            {firewall.rules_evaluated?.length > 0 && (
              <>
                <div style={{ fontSize: 10, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '1px', color: 'var(--tx-3)', marginBottom: 7 }}>Rules Evaluated</div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 5 }}>
                  {firewall.rules_evaluated.map((rule, i) => (
                    <span key={i} style={{ fontSize: 10, padding: '2px 8px', background: 'rgba(255,255,255,0.03)', border: '1px solid var(--border)', borderRadius: 'var(--r-full)', color: 'var(--tx-3)' }}>
                      {rule}
                    </span>
                  ))}
                </div>
              </>
            )}
            {firewall.timestamp && (
              <div style={{ fontSize: 11, color: 'var(--tx-3)', marginTop: 10 }}>
                Evaluated: {new Date(firewall.timestamp).toLocaleString()}
              </div>
            )}
          </div>
        </div>
      )}
    </>
  )
}

/* ─── TreatmentTab ──────────────────────────────────── */
function TreatmentTab({ treatments }) {
  const [active, setActive] = useState('allopathy')
  if (!treatments) return (
    <div style={{ color: 'var(--tx-3)', fontSize: 13, padding: '16px 0' }}>
      No treatment data — firewall redirected this case for emergency care.
    </div>
  )
  const icons = { allopathy: '💊', ayurveda: '🌿', homeopathy: '⚗️' }
  const plan = treatments[active]
  return (
    <>
      <div className="tx-tabs">
        {['allopathy', 'ayurveda', 'homeopathy'].map(k => (
          <button key={k} className={`tx-tab ${active === k ? 'active' : ''}`} onClick={() => setActive(k)}>
            {icons[k]} {k.charAt(0).toUpperCase() + k.slice(1)}
          </button>
        ))}
      </div>
      {plan && (
        <>
          <div className="tx-diagnosis">{plan.diagnosis}</div>

          {plan.recommendations?.length > 0 && (
            <><div className="tx-section-label">Recommendations</div>
              <ul className="tx-list">{plan.recommendations.map((r, i) => <li key={i}>{r}</li>)}</ul></>
          )}
          {plan.precautions?.length > 0 && (
            <><div className="tx-section-label">Precautions</div>
              <ul className="tx-list">{plan.precautions.map((p, i) => <li key={i}>{p}</li>)}</ul></>
          )}
          {plan.warnings?.length > 0 && (
            <><div className="tx-section-label" style={{ color: 'var(--orange)' }}>⚠ Warnings</div>
              <ul className="tx-list">
                {plan.warnings.map((w, i) => (
                  <li key={i} style={{ borderColor: 'rgba(251,146,60,0.2)', color: 'var(--orange)' }}>{w}</li>
                ))}
              </ul></>
          )}

          {/* Evidence links — from backend EvidenceLink[] */}
          {plan.evidence_links?.length > 0 && (
            <>
              <div className="tx-section-label">📚 Supporting Evidence</div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                {plan.evidence_links.map((ev, i) => (
                  <div key={i} style={{ padding: '10px 12px', background: 'rgba(96,211,191,0.05)', border: '1px solid rgba(96,211,191,0.15)', borderRadius: 'var(--r-md)' }}>
                    <div style={{ fontSize: 12, fontWeight: 700, color: 'var(--teal)', marginBottom: 5 }}>{ev.guideline}</div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                      <span style={{ fontSize: 11, color: 'var(--tx-3)' }}>Confidence: <strong style={{ color: 'var(--tx-2)' }}>{((ev.confidence || 0) * 100).toFixed(0)}%</strong></span>
                      {ev.matched_features?.length > 0 && (
                        <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap' }}>
                          {ev.matched_features.map(f => <span key={f} style={{ fontSize: 10, padding: '1px 6px', background: 'var(--teal-dim)', borderRadius: 'var(--r-full)', color: 'var(--teal)' }}>{f}</span>)}
                        </div>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </>
          )}

          {plan.sources?.length > 0 && (
            <><div className="tx-section-label">Sources</div>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 5 }}>
                {plan.sources.map((s, i) => (
                  <span key={i} style={{ fontSize: 10, padding: '2px 8px', background: 'rgba(255,255,255,0.04)', border: '1px solid var(--border)', borderRadius: 'var(--r-full)', color: 'var(--tx-3)' }}>{s}</span>
                ))}
              </div></>
          )}
        </>
      )}
    </>
  )
}

/* ─── PatternsTab ───────────────────────────────────── */
function PatternsTab({ patterns }) {
  if (!patterns) return <div style={{ color: 'var(--tx-3)', fontSize: 13 }}>No pattern data.</div>
  return (
    <>
      {/* Dominant pattern + highest weight banner */}
      {(patterns.dominant_pattern || patterns.highest_severity_weight > 0) && (
        <div style={{ display: 'flex', gap: 10, marginBottom: 14 }}>
          {patterns.dominant_pattern && (
            <div style={{ flex: 1, padding: '11px 14px', background: 'rgba(192,132,252,0.08)', border: '1px solid rgba(192,132,252,0.2)', borderRadius: 'var(--r-md)' }}>
              <div style={{ fontSize: 10, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '1px', color: 'var(--purple)', marginBottom: 3 }}>Dominant Pattern</div>
              <div style={{ fontSize: 14, fontWeight: 700 }}>{patterns.dominant_pattern}</div>
            </div>
          )}
          {patterns.highest_severity_weight > 0 && (
            <div style={{ flex: 1, padding: '11px 14px', background: 'rgba(248,113,113,0.07)', border: '1px solid rgba(248,113,113,0.18)', borderRadius: 'var(--r-md)' }}>
              <div style={{ fontSize: 10, fontWeight: 700, textTransform: 'uppercase', letterSpacing: '1px', color: 'var(--red)', marginBottom: 3 }}>Highest Severity</div>
              <div style={{ fontSize: 14, fontWeight: 700, color: 'var(--red)' }}>{(patterns.highest_severity_weight * 100).toFixed(0)}%</div>
            </div>
          )}
        </div>
      )}

      {patterns.has_red_flag && (
        <div className="safety-banner warn" style={{ marginBottom: 14 }}>⚠ Red flag detected — immediate attention may be required</div>
      )}

      {patterns.patterns?.length > 0 ? (
        <div className="pattern-list">
          {patterns.patterns.map((p, i) => (
            <div key={i} className={`pattern-item ${(p.severity_weight || 0) > 0.7 ? 'red-flag' : ''}`}>
              <div className="pattern-name">{p.name}</div>
              <div className="pattern-note">{p.clinical_note}</div>
              <div style={{ marginBottom: 6 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: 11, color: 'var(--tx-3)', marginBottom: 4 }}>
                  <span>Severity weight</span>
                  <span style={{ fontWeight: 700, color: (p.severity_weight || 0) > 0.7 ? 'var(--red)' : 'var(--teal)' }}>{((p.severity_weight || 0) * 100).toFixed(0)}%</span>
                </div>
                <div className="prog-bar-wrap">
                  <div className="prog-bar" style={{ width: `${(p.severity_weight || 0) * 100}%`, background: (p.severity_weight || 0) > 0.7 ? 'var(--red)' : 'linear-gradient(90deg,var(--teal),var(--cyan))' }} />
                </div>
              </div>
              <div className="pattern-meta">
                {p.matched_symptoms?.map(s => <span key={s} className="pattern-tag">{s.replace(/_/g, ' ')}</span>)}
              </div>
            </div>
          ))}
        </div>
      ) : (
        <div style={{ color: 'var(--tx-3)', fontSize: 13, padding: '20px 0' }}>No clinical patterns detected.</div>
      )}
    </>
  )
}

/* ─── IntelligenceTab ───────────────────────────────── */
function IntelligenceTab({ uncertainty, fusion }) {
  return (
    <>
      {/* Metrics */}
      <div className="metrics-grid">
        {uncertainty && (
          <>
            <div className="metric-tile">
              <div className="metric-tile-label">Uncertainty</div>
              <div className="metric-tile-val" style={{ color: uncertainty.uncertainty_score > 0.6 ? 'var(--red)' : uncertainty.uncertainty_score > 0.3 ? 'var(--orange)' : 'var(--green)' }}>
                {fmt(uncertainty.uncertainty_score)}<span style={{ fontSize: 14 }}>%</span>
              </div>
              <div className="metric-tile-sub">analysis uncertainty</div>
            </div>
            <div className="metric-tile">
              <div className="metric-tile-label">Completeness</div>
              <div className="metric-tile-val" style={{ color: uncertainty.data_completeness > 0.7 ? 'var(--green)' : 'var(--orange)' }}>
                {fmt(uncertainty.data_completeness)}<span style={{ fontSize: 14 }}>%</span>
              </div>
              <div className="metric-tile-sub">data quality</div>
            </div>
            <div className="metric-tile">
              <div className="metric-tile-label">Diagnosis</div>
              <div className="metric-tile-val" style={{ color: uncertainty.diagnosis_allowed ? 'var(--green)' : 'var(--red)', fontSize: 18 }}>
                {uncertainty.diagnosis_allowed ? 'Allowed' : 'Blocked'}
              </div>
              <div className="metric-tile-sub">pipeline decision</div>
            </div>
          </>
        )}
        {fusion && (
          <>
            <div className="metric-tile">
              <div className="metric-tile-label">Fused Score</div>
              <div className="metric-tile-val" style={{ color: 'var(--teal)' }}>{fmt(fusion.fused_score)}<span style={{ fontSize: 14 }}>%</span></div>
              <div className="metric-tile-sub">{fusion.dominant_signal}</div>
            </div>
            <div className="metric-tile">
              <div className="metric-tile-label">Rule Signal</div>
              <div className="metric-tile-val" style={{ color: 'var(--cyan)' }}>{fmt(fusion.rule_score)}<span style={{ fontSize: 14 }}>%</span></div>
              <div className="metric-tile-sub">weight: {fmt(fusion.rule_weight)}%</div>
            </div>
            <div className="metric-tile">
              <div className="metric-tile-label">ML Signal</div>
              <div className="metric-tile-val" style={{ color: 'var(--purple)' }}>{fmt(fusion.ml_score)}<span style={{ fontSize: 14 }}>%</span></div>
              <div className="metric-tile-sub">weight: {fmt(fusion.ml_weight)}%</div>
            </div>
            <div className="metric-tile">
              <div className="metric-tile-label">RAG Signal</div>
              <div className="metric-tile-val" style={{ color: 'var(--yellow)' }}>{fmt(fusion.rag_score)}<span style={{ fontSize: 14 }}>%</span></div>
              <div className="metric-tile-sub">weight: {fmt(fusion.rag_weight)}%</div>
            </div>
          </>
        )}
      </div>

      {/* Fusion reasoning */}
      {fusion?.fusion_reasoning && (
        <div className="card">
          <div className="card-head">
            <span className="card-head-icon">⚡</span>
            <span className="card-head-title">Fusion Reasoning</span>
          </div>
          <div className="card-body">
            <p style={{ fontSize: 13, color: 'var(--tx-2)', lineHeight: 1.7 }}>{fusion.fusion_reasoning}</p>
          </div>
        </div>
      )}

      {/* Uncertainty factors */}
      {uncertainty?.uncertainty_factors?.length > 0 && (
        <div className="card">
          <div className="card-head">
            <span className="card-head-icon">📉</span>
            <span className="card-head-title">Uncertainty Factors</span>
          </div>
          <div className="card-body">
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 7 }}>
              {uncertainty.uncertainty_factors.map((f, i) => (
                <span key={i} style={{ fontSize: 11, padding: '3px 10px', background: 'rgba(250,204,21,0.08)', border: '1px solid rgba(250,204,21,0.2)', borderRadius: 'var(--r-full)', color: 'var(--yellow)' }}>{f}</span>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Completeness factors */}
      {uncertainty?.completeness_factors?.length > 0 && (
        <div className="card">
          <div className="card-head">
            <span className="card-head-icon">📈</span>
            <span className="card-head-title">Completeness Factors</span>
          </div>
          <div className="card-body">
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: 7 }}>
              {uncertainty.completeness_factors.map((f, i) => (
                <span key={i} style={{ fontSize: 11, padding: '3px 10px', background: 'rgba(74,222,128,0.07)', border: '1px solid rgba(74,222,128,0.2)', borderRadius: 'var(--r-full)', color: 'var(--green)' }}>{f}</span>
              ))}
            </div>
          </div>
        </div>
      )}
    </>
  )
}

/* ─── ResultsView ───────────────────────────────────── */
function ResultsView({ data, onReset }) {
  const [tab, setTab] = useState('summary')
  const { triage, treatments, safety, patterns, uncertainty, fusion, followup, trace, firewall } = data
  const risk = (triage?.risk_level || 'routine').toString().toLowerCase().replace(' ', '-')

  const tabCount = {
    safety: (safety?.alerts?.length || 0) + (firewall && !firewall.cleared ? 1 : 0),
    patterns: patterns?.patterns?.length || 0,
    followup: followup?.questions?.length || 0,
    triage: (triage?.reasoning?.features_detected?.length || 0) + (triage?.reasoning?.rules_triggered?.length || 0),
  }

  return (
    <>
      {/* Risk bar */}
      <div className={`risk-bar ${risk}`}>
        <span className={`risk-badge ${risk}`}>{risk.replace('-', ' ')}</span>
        <div className="risk-text">
          <div className="risk-desc">{triage?.reasoning?.triage_reasoning?.[0] || 'Triage complete'}</div>
        </div>
        <div className="risk-conf">
          <div className="risk-meta">
            <div>confidence</div>
            <div style={{ fontWeight: 700, color: 'var(--tx-1)' }}>{Math.round((triage?.confidence || 0) * 100)}%</div>
          </div>
          <ConfRing value={triage?.confidence || 0} />
        </div>
        <button className="reset-btn" onClick={onReset} title="New analysis">
          ↩ New
        </button>
      </div>

      {/* Tab bar */}
      <div className="tabs-bar">
        {TABS.map(t => (
          <button key={t.id} className={`tab-btn ${tab === t.id ? 'active' : ''}`} onClick={() => setTab(t.id)}>
            {t.icon} {t.label}
            {tabCount[t.id] > 0 && <span className="tab-count">{tabCount[t.id]}</span>}
          </button>
        ))}
      </div>

      {/* Tab content */}
      <div className="tab-content" key={tab}>
        {tab === 'summary' && <SummaryTab data={data} />}
        {tab === 'triage' && <TriageTab triage={triage} />}
        {tab === 'safety' && <SafetyTab safety={safety} firewall={firewall} />}
        {tab === 'treatment' && <TreatmentTab treatments={treatments} />}
        {tab === 'patterns' && <PatternsTab patterns={patterns} />}
        {tab === 'intel' && <IntelligenceTab uncertainty={uncertainty} fusion={fusion} />}
        {tab === 'followup' && (
          followup ? (
            <div className="card">
              <div className="card-head">
                <span className="card-head-icon">❓</span>
                <span className="card-head-title">Follow-up Questions</span>
                <span className="card-head-badge" style={{ background: 'rgba(192,132,252,0.1)', color: 'var(--purple)', border: '1px solid rgba(192,132,252,0.2)', borderRadius: 'var(--r-full)', padding: '2px 10px', fontSize: 10, fontWeight: 700, marginLeft: 'auto' }}>
                  {followup.priority}
                </span>
              </div>
              <div className="card-body">
                <div className="fup-reason">{followup.reason}</div>
                <div className="fup-list">
                  {followup.questions.map((q, i) => (
                    <div key={i} className="fup-item">
                      <span className="fup-num">{i + 1}</span><span>{q}</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          ) : (
            <div style={{ color: 'var(--tx-3)', fontSize: 13, padding: '20px 0' }}>
              No follow-up questions — sufficient data provided.
            </div>
          )
        )}
        {tab === 'trace' && trace && (
          <div className="card">
            <div className="card-head">
              <span className="card-head-icon">🔩</span>
              <span className="card-head-title">Pipeline Execution Trace</span>
            </div>
            <div className="card-body">
              <div className="trace-grid">
                {Object.entries(trace).map(([k, v]) => (
                  <div key={k} className="trace-item">
                    <div className="trace-key">{k.replace('step_', '').replace(/_/g, ' ')}</div>
                    <div className="trace-val">{v}</div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}
      </div>
    </>
  )
}

/* ─── Main App ──────────────────────────────────────── */
export default function App() {
  const [form, setForm] = useState({
    age: '', gender: 'male', symptoms: [],
    duration_days: '', severity: 'medium',
    existing_conditions: [], medications: [], allergies: [],
    language: 'en', raw_text: '',
  })
  const [state, setState] = useState('idle')
  const [result, setResult] = useState(null)
  const [errorMsg, setErrorMsg] = useState('')

  const upd = (k, v) => setForm(f => ({ ...f, [k]: v }))
  const toggleSym = useCallback(id => {
    setForm(f => ({ ...f, symptoms: f.symptoms.includes(id) ? f.symptoms.filter(s => s !== id) : [...f.symptoms, id] }))
  }, [])

  const canSubmit = form.symptoms.length > 0 && form.age && form.duration_days
  const reset = () => { setState('idle'); setResult(null); setErrorMsg('') }

  const analyze = async () => {
    if (!canSubmit) return
    setState('loading')
    setResult(null)
    setErrorMsg('')
    try {
      const payload = {
        age: parseInt(form.age),
        gender: form.gender,
        symptoms: form.symptoms.map(s => s.replace(/_/g, ' ')),
        duration_days: parseInt(form.duration_days),
        severity: form.severity,
        existing_conditions: form.existing_conditions,
        medications: form.medications,
        allergies: form.allergies,
        language: form.language,
        ...(form.raw_text.trim() && { raw_text: form.raw_text.trim() }),
      }
      const res = await fetch('/analyze', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
      if (!res.ok) {
        const err = await res.json().catch(() => ({ detail: `HTTP ${res.status}` }))
        throw new Error(err.detail || `HTTP ${res.status}`)
      }
      setResult(await res.json())
      setState('result')
    } catch (e) {
      setErrorMsg(e.message)
      setState('error')
    }
  }

  return (
    <div className="shell">
      {/* Nav */}
      <nav className="topnav">
        <div className="nav-logo">
          <div className="nav-logo-icon">🩺</div>
          <span className="nav-brand">MediWeave</span>
        </div>
        <div className="nav-divider" />
        <span className="nav-subtitle">AI-Powered Multilingual Telehealth Decision Engine</span>
        <div className="nav-spacer" />
        <div className="nav-status"><span className="blink-dot" /> API Online</div>
      </nav>

      <div className="body">

        {/* ── Left Form Pane ── */}
        <aside className="left-pane">
          <div className="pane-head">
            <div className="pane-title"><span>👤</span> Patient Intake</div>
            <div className="pane-sub">Fill in details · Select symptoms · Analyze</div>
          </div>

          <div className="pane-scroll">

            {/* Demographics */}
            <div className="sec-label">Demographics</div>
            <div className="f-row">
              <div>
                <label className="f-label">Age *</label>
                <input className="f-input" type="number" min="0" max="120" placeholder="e.g. 45" value={form.age} onChange={e => upd('age', e.target.value)} />
              </div>
              <div>
                <label className="f-label">Gender *</label>
                <select className="f-input" value={form.gender} onChange={e => upd('gender', e.target.value)}>
                  <option value="male">Male</option>
                  <option value="female">Female</option>
                  <option value="other">Other</option>
                </select>
              </div>
            </div>
            <div className="f-row">
              <div>
                <label className="f-label">Duration (days) *</label>
                <input className="f-input" type="number" min="0" placeholder="e.g. 3" value={form.duration_days} onChange={e => upd('duration_days', e.target.value)} />
              </div>
              <div>
                <label className="f-label">Language</label>
                <select className="f-input" value={form.language} onChange={e => upd('language', e.target.value)}>
                  <option value="en">English</option>
                  <option value="hi">Hindi</option>
                  <option value="es">Spanish</option>
                  <option value="fr">French</option>
                  <option value="de">German</option>
                </select>
              </div>
            </div>

            <div className="sec-gap" />

            {/* Severity */}
            <div className="sec-label">Severity</div>
            <div className="sev-group" style={{ marginBottom: 20 }}>
              {['low', 'medium', 'high'].map(sv => (
                <div key={sv} className={`sev-btn ${sv} ${form.severity === sv ? 'active' : ''}`} onClick={() => upd('severity', sv)}>
                  {sv === 'low' ? '🟢 Low' : sv === 'medium' ? '🟡 Medium' : '🔴 High'}
                </div>
              ))}
            </div>

            {/* Symptoms */}
            <div className="sec-label">
              Symptoms *
              <span style={{ marginLeft: 8, fontWeight: 400, color: 'var(--teal)', fontSize: 11 }}>
                {form.symptoms.length > 0 ? `${form.symptoms.length} selected` : 'select at least 1'}
              </span>
            </div>
            <div className="sym-grid" style={{ marginBottom: 20 }}>
              {SYMPTOMS.map(s => (
                <div key={s.id} className={`sym-item ${form.symptoms.includes(s.id) ? 'on' : ''}`} onClick={() => toggleSym(s.id)}>
                  <span className="sym-icon">{s.icon}</span>
                  <span style={{ flex: 1, fontSize: 11.5 }}>{s.label}</span>
                  <span className="sym-check">
                    {form.symptoms.includes(s.id) && (
                      <svg width="8" height="7" viewBox="0 0 8 7"><path d="M1 3.5L3 5.5L7 1" stroke="#05080f" strokeWidth="1.8" strokeLinecap="round" fill="none" /></svg>
                    )}
                  </span>
                </div>
              ))}
            </div>

            {/* Free-text optional description */}
            <div className="sec-label">Free-text Description <span style={{ fontWeight: 400, fontSize: 10 }}>(optional — processed by NLP)</span></div>
            <div className="f-full" style={{ marginBottom: 20 }}>
              <textarea className="f-input" rows="3" placeholder="Describe symptoms in your own words, e.g. 'I have sharp chest pain that started yesterday morning…'"
                value={form.raw_text} onChange={e => upd('raw_text', e.target.value)}
                style={{ resize: 'vertical', minHeight: 70, lineHeight: 1.5 }} />
            </div>

            {/* Medical history */}
            <div className="sec-label">Medical History <span style={{ fontWeight: 400, fontSize: 10 }}>(optional, press Enter to add)</span></div>
            <div className="f-full">
              <label className="f-label">Existing Conditions</label>
              <TagInput values={form.existing_conditions} onChange={v => upd('existing_conditions', v)} placeholder="e.g. hypertension, diabetes" />
            </div>
            <div className="f-full">
              <label className="f-label">Current Medications</label>
              <TagInput values={form.medications} onChange={v => upd('medications', v)} placeholder="e.g. aspirin, metformin" />
            </div>
            <div className="f-full">
              <label className="f-label">Known Allergies</label>
              <TagInput values={form.allergies} onChange={v => upd('allergies', v)} placeholder="e.g. penicillin, sulfa" />
            </div>

            <div className="submit-wrap">
              <button className="submit-btn" onClick={analyze} disabled={!canSubmit || state === 'loading'}>
                {state === 'loading' ? (
                  <><svg width="16" height="16" viewBox="0 0 16 16" style={{ animation: 'spin 0.8s linear infinite' }}>
                    <circle cx="8" cy="8" r="6" stroke="rgba(0,0,0,0.3)" strokeWidth="2.5" fill="none" />
                    <path d="M8 2 A6 6 0 0 1 14 8" stroke="#05080f" strokeWidth="2.5" strokeLinecap="round" fill="none" />
                  </svg> Analyzing…</>
                ) : <>🔬 Analyze Patient</>}
              </button>
            </div>

          </div>
        </aside>

        {/* ── Right Results Pane ── */}
        <div className="right-pane">
          {state === 'idle' && (
            <div className="idle-screen">
              <div className="idle-orb">🩺</div>
              <div className="idle-title">Ready to Diagnose</div>
              <div className="idle-sub">Fill in the patient details on the left and click <strong>Analyze Patient</strong> to run the 9-stage AI decision engine.</div>
              <div className="idle-pills">
                {['Rule-based Triage', 'ML Classification', 'RAG Evidence', 'Allopathy · Ayurveda · Homeopathy', 'Safety Firewall', 'Multi-signal Fusion', 'Clinical Patterns', 'Full Audit Trace'].map(p => (
                  <span key={p} className="idle-pill">{p}</span>
                ))}
              </div>
            </div>
          )}

          {state === 'loading' && <LoadingScreen />}

          {state === 'error' && (
            <div className="error-box">
              <h4>⚠ Analysis Failed</h4>
              <p>{errorMsg}</p>
              <p style={{ marginTop: 8, fontSize: 12, opacity: 0.7 }}>Ensure the MediWeave API is running at http://localhost:8000</p>
              <button onClick={reset} style={{ marginTop: 12, background: 'rgba(255,255,255,0.05)', border: '1px solid var(--border)', borderRadius: 'var(--r-sm)', color: 'var(--tx-2)', fontSize: 12, padding: '6px 14px', cursor: 'pointer' }}>↩ Try Again</button>
            </div>
          )}

          {state === 'result' && result && (
            <div className="results-pane">
              <ResultsView data={result} onReset={reset} />
            </div>
          )}
        </div>

      </div>
    </div>
  )
}
