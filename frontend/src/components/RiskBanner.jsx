export default function RiskBanner({ risk, reasons, unchecked }) {
  const text = unchecked
    ? [...reasons, 'Crosswind not checked'].join(', ')
    : reasons.join(', ')

  return (
    <section className={`risk-banner ${risk || 'Unavailable'}`} aria-live="polite">
      <strong>{risk === 'Unavailable' ? 'Unavailable' : `${risk} delay risk`}</strong>
      {text && <p>{text}</p>}
    </section>
  )
}
