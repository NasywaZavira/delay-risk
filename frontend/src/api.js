export async function getStations() {
  const response = await fetch('/api/stations')
  if (!response.ok) throw new Error('Could not load stations')
  return response.json()
}

export async function getWeather(id) {
  const query = id ? `?id=${encodeURIComponent(id)}` : ''
  const response = await fetch(`/api/weather${query}`)
  if (!response.ok) throw new Error('Could not load weather')
  return response.json()
}
