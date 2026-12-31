export default function RunwayDiagram({ weather }) {
  const rotation = weather.heading == null ? 0 : weather.heading
  return (
    <svg className="runway-diagram" viewBox="0 0 200 200" role="img" aria-label="Runway and wind direction">
      <circle cx="100" cy="100" r="95" fill="none" stroke="currentColor" opacity=".35" />
      <text x="100" y="18" textAnchor="middle" fill="currentColor">N</text>
      {weather.heading != null && (
        <g transform={`rotate(${rotation} 100 100)`}>
          <rect x="86" y="35" width="28" height="130" rx="4" />
          <path d="M100 45V155" fill="none" stroke="#fff" strokeDasharray="10 8" />
          <text x="100" y="180" textAnchor="middle" fill="currentColor">{weather.le}</text>
          <text x="100" y="30" textAnchor="middle" fill="currentColor">{weather.he}</text>
        </g>
      )}
      {typeof weather.wind_dir === 'number' && weather.wind_speed > 0 && (
        <path
          d="M100 6V62M90 48L100 64L110 48"
          transform={`rotate(${weather.wind_dir} 100 100)`}
          fill="none"
          stroke="#e8590c"
          strokeWidth="5"
        />
      )}
    </svg>
  )
}
