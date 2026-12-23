import { useState } from 'react'

type Row = { region: string; month: string; cases: number; risk: string }
const KEY = 'denguesense-alerts'
const NEXT: Record<string, string> = { OPEN: 'ACKNOWLEDGED', ACKNOWLEDGED: 'RESOLVED' }

function load(): Record<string, string> {
  try { return JSON.parse(localStorage.getItem(KEY) ?? '{}') } catch { return {} }
}

export default function Alerts({ rows }: { rows: Row[] }) {
  const [state, setState] = useState(load)
  const alerts = rows.filter((r) => r.risk === 'HIGH' || r.risk === 'CRITICAL')

  function advance(id: string, status: string) {
    const next = { ...state, [id]: NEXT[status] }
    setState(next)
    try { localStorage.setItem(KEY, JSON.stringify(next)) } catch { /* storage unavailable */ }
  }

  return (
    <section className="card">
      <h2>Alerts (need human verification)</h2>
      {alerts.length === 0 && <p>No high-risk forecasts.</p>}
      <ul>
        {alerts.map((a) => {
          const id = `${a.region}|${a.month}`
          const status = state[id] ?? 'OPEN'
          return (
            <li key={id}>
              <strong>{a.risk}</strong> {a.region}, {a.month}: forecast {a.cases} cases, high against
              this region’s history. Status: {status}{' '}
              {NEXT[status] && (
                <button onClick={() => advance(id, status)}>
                  {status === 'OPEN' ? 'Acknowledge' : 'Resolve'}
                </button>
              )}
            </li>
          )
        })}
      </ul>
    </section>
  )
}
