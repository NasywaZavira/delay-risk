export default function WeatherValues({ weather }) {
  const reportTime = weather.raw?.match(/\b(\d{2})(\d{2})(\d{2})Z\b/)
  const rows = [
    ['Wind from', weather.wind_dir === 'VRB' ? 'Variable' : weather.wind_dir == null ? 'Unknown' : `${weather.wind_dir}°`],
    ['Wind speed', weather.wind_speed == null ? 'Unknown' : `${weather.wind_speed} kt`],
    ['Gusts', weather.wind_gust == null ? 'None reported' : `${weather.wind_gust} kt`],
    ['Crosswind', weather.crosswind_kt == null ? 'Unknown' : `${weather.crosswind_kt} kt`],
    ['Visibility', weather.visibility_m == null ? 'Unknown' : `${weather.visibility_m.toLocaleString()} m`],
    ['Ceiling', weather.ceiling_ft == null ? 'None listed' : `${weather.ceiling_ft} ft`],
    ['Weather', weather.weather || 'None reported'],
    ['Report time', reportTime ? `Day ${reportTime[1]}, ${reportTime[2]}:${reportTime[3]} UTC` : 'Unknown'],
  ]

  return (
    <dl className="weather-values">
      {rows.map(([label, value]) => (
        <div key={label}>
          <dt>{label}</dt>
          <dd>{value}</dd>
        </div>
      ))}
    </dl>
  )
}
