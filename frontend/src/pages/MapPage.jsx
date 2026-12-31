import { useEffect, useState } from 'react'
import { MapContainer, TileLayer, CircleMarker, Popup } from 'react-leaflet'
import { Link } from 'react-router-dom'
import { getStations } from '../api'

const colors = {
  Low: '#1d7a46',
  Possible: '#f2c230',
  Likely: '#b3261e',
  Unavailable: '#777',
}

export default function MapPage() {
  const [stations, setStations] = useState([])
  const [status, setStatus] = useState('Loading...')

  useEffect(() => {
    getStations()
      .then((items) => {
        setStations(items)
        setStatus(`${items.length} airports with reports`)
      })
      .catch(() => setStatus('Could not load. Check the backend.'))
  }, [])

  return (
    <main className="map-page">
      <header>
        <b>Indonesia delay risk</b> · {status}
        <small>Green low, yellow possible, red likely, grey unavailable.</small>
      </header>
      <MapContainer center={[-2.5, 118]} zoom={5} className="map">
        <TileLayer
          attribution="&copy; OpenStreetMap contributors"
          url="https://tile.openstreetmap.org/{z}/{x}/{y}.png"
        />
        {stations.map((station) => (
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
