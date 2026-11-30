// The assistant's mark: a four-point spark, the usual shorthand for "AI wrote
// this". It inherits the button's ink, so it needs no colour of its own. While
// the model is working the spark twinkles, so the button reads as alive.
export default function AiIcon({ active = false }) {
  return (
    <svg
      className={active ? 'btn-icon is-active' : 'btn-icon'}
      viewBox="0 0 20 20"
      fill="currentColor"
      aria-hidden="true"
      focusable="false"
    >
      <path
        className="ai-spark ai-spark-main"
        d="M12 2c.4 4.1 2.9 6.6 7 7-4.1.4-6.6 2.9-7 7-.4-4.1-2.9-6.6-7-7 4.1-.4 6.6-2.9 7-7Z"
      />
      <path
        className="ai-spark ai-spark-small"
        d="M5.5 12.5c.2 1.5 1 2.3 2.5 2.5-1.5.2-2.3 1-2.5 2.5-.2-1.5-1-2.3-2.5-2.5 1.5-.2 2.3-1 2.5-2.5Z"
      />
    </svg>
  )
}
