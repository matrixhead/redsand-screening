// Two labels stacked in the same grid cell. The button always takes the width
// of the longer one, so swapping to the busy wording cannot resize it.
export default function BusyLabel({ busy, idle, active }) {
  return (
    <span className="btn-label">
      <span className={busy ? 'is-out' : undefined}>{idle}</span>
      <span className={busy ? undefined : 'is-out'}>{active}</span>
    </span>
  )
}
