import { useEffect, useState } from 'react'
import Alerts from './Alerts'

type Row = { region: string; month: string; cases: number; low: number; high: number; risk: string; drivers: string }

export default function Forecasts() {
  const [rows, setRows] = useState<Row[]>([])
  const [note, setNote] = useState('Loading forecasts…')
  useEffect(() => {
    fetch('/forecasts.json')
      .then((r) => { if (!r.ok) throw new Error(); return r.json() })
      .then((d: Row[]) => { setRows(d); setNote('') })
      .catch(() => setNote('No forecasts yet. Run ml-engine/predict.py.'))
  }, [])
  return (
    <>
    <Alerts rows={rows} />
    <section className="card">
      <h2>One-Month Forecast (demonstration data)</h2>
      <p>{note || 'Month after the last record. Analytical signal only; needs human verification. Drivers show model associations, not causes; lagN = cases N months earlier.'}</p>
      <div className="table-wrap">
        <table>
          <thead><tr><th>Region</th><th>Month</th><th>Cases</th><th>Error range</th><th>Risk</th><th>Top SHAP drivers (cases)</th></tr></thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.region}><td>{r.region}</td><td>{r.month}</td><td>{r.cases}</td><td>{r.low}–{r.high}</td><td>{r.risk}</td><td>{r.drivers}</td></tr>
            ))}
          </tbody>
        </table>
      </div>
      <p><a href="/report.csv" download>Download CSV report</a></p>
    </section>
    </>
  )
}
