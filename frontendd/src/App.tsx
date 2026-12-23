import { useEffect, useState } from 'react'
import { fetchMetrics, fetchStatus, fetchAggregates, fetchEvents, type Metrics, type Status, type Aggregate, type Event } from './services/api'
import './App.css'
import Weather from './Weather'
import Forecasts from './Forecasts'

function App() {
  const [metrics, setMetrics] = useState<Metrics | null>(null)
  const [status, setStatus] = useState<Status | null>(null)
  const [aggregates, setAggregates] = useState<Aggregate[]>([])
  const [events, setEvents] = useState<Event[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [regionFilter, setRegionFilter] = useState('')

  useEffect(() => {
    loadData()
    const interval = setInterval(loadData, 15000) // refresh every 15s
    return () => clearInterval(interval)
  }, [regionFilter])

  async function loadData() {
    try {
      setError(null)
      const [m, s, a, e] = await Promise.all([
        fetchMetrics(),
        fetchStatus(),
        fetchAggregates({ region: regionFilter || undefined, size: 50 }),
        fetchEvents({ region: regionFilter || undefined, size: 20 }),
      ])
      setMetrics(m)
      setStatus(s)
      setAggregates(a.content)
      setEvents(e.content)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load data')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="app-shell">
        <div className="loading">Loading DengueSense dashboard…</div>
      </div>
    )
  }

  return (
    <div className="app-shell">
      <header className="header">
        <div className="header-left">
          <h1 className="logo">DengueSense</h1>
          <span className="tagline">Public Health Surveillance Platform</span>
        </div>
        <div className="header-right">
          <span className={`status-badge ${status?.status === 'UP' ? 'up' : 'down'}`}>
            {status?.status ?? 'UNKNOWN'}
          </span>
          <span className="version">v{status?.version ?? '—'}</span>
        </div>
      </header>

      {error && (
        <div className="error-banner">
          <strong>Connection issue:</strong> {error}
          <button onClick={loadData}>Retry</button>
        </div>
      )}

      <section className="metrics-grid">
        <MetricCard label="Total Events" value={metrics?.totalEvents ?? 0} />
        <MetricCard label="Total Cases" value={metrics?.totalCases ?? 0} accent="warning" />
        <MetricCard label="Total Deaths" value={metrics?.totalDeaths ?? 0} accent="danger" />
        <MetricCard label="Regions" value={metrics?.distinctRegions ?? 0} />
        <MetricCard label="Aggregates" value={metrics?.totalAggregates ?? 0} />
      </section>

      <section className="filters">
        <label>
          Region filter
          <select value={regionFilter} onChange={(e) => setRegionFilter(e.target.value)}>
            <option value="">All regions</option>
            <option value="Hyderabad">Hyderabad</option>
            <option value="Khammam">Khammam</option>
            <option value="Medchal-Malkajgiri">Medchal-Malkajgiri</option>
            <option value="Nizamabad">Nizamabad</option>
            <option value="Ranga Reddy">Ranga Reddy</option>
          </select>
        </label>
      </section>

      <div className="content-grid">
        <section className="card">
          <h2>Recent Aggregates</h2>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Region</th>
                  <th>Date</th>
                  <th>Cases</th>
                  <th>Deaths</th>
                  <th>Events</th>
                </tr>
              </thead>
              <tbody>
                {aggregates.length === 0 ? (
                  <tr><td colSpan={5} className="empty">No aggregate data yet. Start the producer and Spark job.</td></tr>
                ) : (
                  aggregates.map((a) => (
                    <tr key={`${a.region}-${a.aggregateDate}`}>
                      <td>{a.region}</td>
                      <td>{a.aggregateDate}</td>
                      <td>{a.totalCases}</td>
                      <td>{a.totalDeaths}</td>
                      <td>{a.eventCount}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>

        <section className="card">
          <h2>Recent Events</h2>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Region</th>
                  <th>Cases</th>
                  <th>Deaths</th>
                  <th>Source</th>
                </tr>
              </thead>
              <tbody>
                {events.length === 0 ? (
                  <tr><td colSpan={5} className="empty">No events yet. Run the Python producer.</td></tr>
                ) : (
                  events.map((ev) => (
                    <tr key={ev.eventId}>
                      <td>{ev.eventDate}</td>
                      <td>{ev.region}</td>
                      <td>{ev.cases}</td>
                      <td>{ev.deaths}</td>
                      <td>{ev.source ?? '—'}</td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </section>
      </div>

      <Forecasts />
      <Weather />
      <footer className="footer">
        <p>
          DengueSense is a portfolio demonstration platform. Data is synthetic / demonstration only
          unless official provenance is verified. Not a clinical decision-support system.
        </p>
      </footer>
    </div>
  )
}

function MetricCard({ label, value, accent }: { label: string; value: number; accent?: string }) {
  return (
    <div className={`metric-card ${accent ?? ''}`}>
      <span className="metric-label">{label}</span>
      <span className="metric-value">{value.toLocaleString()}</span>
    </div>
  )
}

export default App
