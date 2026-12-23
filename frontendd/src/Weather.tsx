import { useEffect, useRef, useState } from 'react'
import L from 'leaflet'
import 'leaflet/dist/leaflet.css'
import { ComposedChart, Bar, Line, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from 'recharts'

type Region = { region: string; matched: string; lat: number; lon: number; months: object[] }

export default function Weather() {
  const [data, setData] = useState<Region[]>([])
  const [pick, setPick] = useState(0)
  const box = useRef<HTMLDivElement>(null)

  useEffect(() => {
    fetch('/weather.json').then((r) => r.json()).then(setData).catch(() => setData([]))
  }, [])

  useEffect(() => {
    if (!box.current || data.length === 0) return
    const map = L.map(box.current).setView([data[0].lat, data[0].lon], 7)
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',
      { attribution: '© OpenStreetMap contributors' }).addTo(map)
    data.forEach((r, i) =>
      L.circleMarker([r.lat, r.lon]).addTo(map).bindTooltip(r.region).on('click', () => setPick(i)))
    return () => { map.remove() }
  }, [data])

  const sel = data[pick]
  return (
    <section className="card">
      <h2>Weather and Map</h2>
      {!sel ? <p>No weather data yet. Run weather-service/fetch_weather.py.</p> : (
        <>
          <div ref={box} style={{ height: 320 }} />
          <p>{sel.region} (point: {sel.matched}). Markers are geocoded points, not district
            boundaries. Weather: Open-Meteo. Trends together do not show cause.</p>
          <ResponsiveContainer width="100%" height={280}>
            <ComposedChart data={sel.months}>
              <XAxis dataKey="month" /><YAxis yAxisId="l" /><YAxis yAxisId="r" orientation="right" />
              <Tooltip /><Legend />
              <Bar yAxisId="l" dataKey="rain" name="Rain (mm)" fill="#60a5fa" />
              <Line yAxisId="r" dataKey="cases" name="Cases" stroke="#ef4444" />
              <Line yAxisId="r" dataKey="temp" name="Temp (°C)" stroke="#f59e0b" />
              <Line yAxisId="r" dataKey="humidity" name="Humidity (%)" stroke="#10b981" />
            </ComposedChart>
          </ResponsiveContainer>
        </>
      )}
    </section>
  )
}
