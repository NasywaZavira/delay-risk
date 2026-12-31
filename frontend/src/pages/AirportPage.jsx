import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { getWeather } from '../api'
import RiskBanner from '../components/RiskBanner'
import RunwayDiagram from '../components/RunwayDiagram'
import WeatherValues from '../components/WeatherValues'

export default function AirportPage() {
  const { id } = useParams()
  const [weather, setWeather] = useState(null)
  const [error, setError] = useState('')
  const [refreshKey, setRefreshKey] = useState(0)

  useEffect(() => {
    setError('')
    getWeather(id)
      .then(setWeather)
      .catch(() => setError('Could not load the weather. Check the backend, then try again.'))
  }, [id, refreshKey])

  return (
    <main className="airport-page">
      <Link to="/">← Indonesia map</Link>
      <h1>{weather ? `${weather.name} (${weather.id}) delay risk` : 'Airport delay risk'}</h1>
      {error ? (
        <RiskBanner risk="Unavailable" reasons={[error]} />
      ) : weather ? (
        <>
          <RiskBanner risk={weather.risk} reasons={weather.reasons} unchecked={weather.crosswind_unchecked} />
          <section className="weather-grid">
            <RunwayDiagram weather={weather} />
            <WeatherValues weather={weather} />
          </section>
          <section>
            <b>Raw report:</b> <code>{weather.raw || '–'}</code>
          </section>
        </>
      ) : (
        <RiskBanner risk="Unavailable" reasons={['Loading…']} />
      )}
      <button type="button" onClick={() => setRefreshKey((value) => value + 1)}>Refresh weather</button>
      <small>Educational use only. Not for flight decisions.</small>
    </main>
  )
}
