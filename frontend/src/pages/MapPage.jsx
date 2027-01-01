import { useEffect, useState } from 'react'
import { MapContainer, TileLayer, CircleMarker, Popup, useMap } from 'react-leaflet'
import { Link } from 'react-router-dom'
import { getStations } from '../api'

const colors = {
  Low: '#1d7a46',
  Possible: '#f2c230',
  Likely: '#b3261e',
  Unavailable: '#777',
}

// Move the map to the search results
function FitResults({ query, results }) {
  const map = useMap()

  useEffect(() => {
    if (query && results.length) {
      map.fitBounds(results.map((s) => [s.lat, s.lon]), { maxZoom: 8, padding: [40, 40] })
    }
  }, [query, results.length > 0]) // eslint-disable-line react-hooks/exhaustive-deps

  return null
}

export default function MapPage() {
  const [stations, setStations] = useState([])
  const [status, setStatus] = useState('Loading...')

  const [search, setSearch] = useState('')
  const [hidden, setHidden] = useState([])

  const query = search.trim().toLowerCase()
  const visible = stations.filter(
    (s) =>
      !hidden.includes(s.risk) &&
      [s.id, s.iata, s.name, s.city].some((text) => (text || '').toLowerCase().includes(query)),
  )

  const toggle = (risk) =>
    setHidden((old) => (old.includes(risk) ? old.filter((r) => r !== risk) : [...old, risk]))

  useEffect(() => {
    const interval = 5 * 60 * 1000
    let lastLoad = 0

    const load = () => {
      lastLoad = Date.now()
      getStations()
        .then((items) => {
          setStations(items)
          const time = new Date().toLocaleTimeString()
          setStatus(`${items.length} airports with reports · last checked ${time}`)
        })
        .catch(() => setStatus('Update failed. Colours shown may be out of date.'))
    }

    // Load only when the tab is visible and the data is due
    const refresh = () => {
      if (!document.hidden && Date.now() - lastLoad >= interval) load()
    }

    load()
    const timer = setInterval(refresh, 30 * 1000)
    document.addEventListener('visibilitychange', refresh)

    return () => {
      clearInterval(timer)
      document.removeEventListener('visibilitychange', refresh)
    }
  }, [])

  return (
    <main className="map-page">
      <header>
        <b>Indonesia delay risk</b> · {status}
        <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.75rem', justifyContent: 'center', padding: '0.5rem' }}>
          <input
            type="search"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search city, name or code"
            aria-label="Search airports"
          />
          {Object.entries(colors).map(([risk, color]) => (
            <label key={risk}>
              <input type="checkbox" checked={!hidden.includes(risk)} onChange={() => toggle(risk)} />{' '}
              <span style={{ color }}>●</span> {risk}
            </label>
          ))}
        </div>
        <small>
          {visible.length} shown. Dashed = crosswind not checked. Educational use only.
        </small>
      </header>
      <MapContainer center={[-2.5, 118]} zoom={5} className="map">
        <TileLayer
          attribution="&copy; OpenStreetMap contributors"
          url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        <FitResults query={query} results={visible} />
        {visible.map((station) => (
          <CircleMarker
            key={station.id}
            center={[station.lat, station.lon]}
            radius={8}
            pathOptions={{
              color: '#111',
              weight: 2,
              fillColor: colors[station.risk] || colors.Unavailable,
              fillOpacity: 0.9,
              dashArray: station.crosswind_unchecked ? '3 3' : undefined,
            }}
          >
            <Popup>
              <strong>{station.id} - {station.name}</strong>
              <p>{station.risk}: {station.reasons.join(', ')}</p>
              <Link to={`/airport/${station.id}`}>Full details</Link>
            </Popup>
          </CircleMarker>
        ))}
      </MapContainer>
    </main>
  )
}