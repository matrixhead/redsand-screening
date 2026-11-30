// The route mark: a ribbon that draws itself out of the origin dot. At rest it
// sits finished; hovering the wordmark re-inks it, the resting mark fading to a
// trace under the copy that draws, so nothing ever blinks out.
export default function Logo() {
  return (
    <svg
      className="logo"
      viewBox="0 0 64 64"
      fill="none"
      aria-hidden="true"
      focusable="false"
    >
      <defs>
        <mask id="logo-route">
          <path
            className="logo-ribbon-mask"
            d="M 25.5 50.5 H 39.5 A 8.5 8.5 0 0 0 39.5 33.5 H 22.5 A 8.5 8.5 0 0 1 22.5 16.5 H 43"
            pathLength="100"
            stroke="#FFFFFF"
            strokeWidth="8"
            strokeLinecap="round"
            fill="none"
          />
          {/* A disc at the ribbon's end cap. The head blooms out of it; a
              straight wipe revealed the concave arrow base as a sliver. */}
          <circle
            className="logo-head-mask"
            cx="43"
            cy="16.5"
            r="13.5"
            fill="#FFFFFF"
          />
        </mask>
      </defs>

      {/* The mark at rest: what the draw above settles into. */}
      <g className="logo-base">
        <circle cx="14.25" cy="50.5" r="3.5" fill="currentColor" />
        <path
          d="M 25.5 53.75 H 39.5 A 11.75 11.75 0 0 0 39.5 30.25 H 22.5 A 5.25 5.25 0 0 1 22.5 19.75 H 42.88 L 42 22.3 Q 41.5 23.8 42.9 23 L 52.4 17.4 Q 54 16.5 52.4 15.6 L 42.9 10 Q 41.5 9.2 42 10.7 L 42.88 13.25 H 22.5 A 11.75 11.75 0 0 0 22.5 36.75 H 39.5 A 5.25 5.25 0 0 1 39.5 47.25 H 25.5 A 3.25 3.25 0 0 0 25.5 53.75 Z"
          fill="currentColor"
        />
      </g>

      {/* The draw: the same mark, revealed along the route as it travels. */}
      <circle className="logo-ping" cx="14.25" cy="50.5" r="3.5" fill="currentColor" />
      <circle className="logo-dot" cx="14.25" cy="50.5" r="3.5" fill="currentColor" />
      <path
        className="logo-ink"
        d="M 25.5 53.75 H 39.5 A 11.75 11.75 0 0 0 39.5 30.25 H 22.5 A 5.25 5.25 0 0 1 22.5 19.75 H 42.88 L 42 22.3 Q 41.5 23.8 42.9 23 L 52.4 17.4 Q 54 16.5 52.4 15.6 L 42.9 10 Q 41.5 9.2 42 10.7 L 42.88 13.25 H 22.5 A 11.75 11.75 0 0 0 22.5 36.75 H 39.5 A 5.25 5.25 0 0 1 39.5 47.25 H 25.5 A 3.25 3.25 0 0 0 25.5 53.75 Z"
        fill="currentColor"
        mask="url(#logo-route)"
      />
    </svg>
  )
}
