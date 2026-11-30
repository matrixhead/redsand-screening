import Logo from './Logo'
import Nav from './Nav'
import ResetButton from './ResetButton'

// One frame for every screen: the bar holds still, only the page below changes.
export default function Shell({
  actions = null,
  fill = false,
  narrow = false,
  children,
}) {
  const page = ['page', narrow && 'narrow', fill && 'fill']
    .filter(Boolean)
    .join(' ')

  return (
    <div className={fill ? 'app app-fill' : 'app'}>
      <header className="appbar">
        <div className="appbar-inner">
          <a className="brand" href="#/">
            <Logo />
            <span className="brand-text">
              <span className="brand-word">SwiftRoute</span>
              <span className="brand-sub">Intake</span>
            </span>
          </a>
          <Nav />
          <div className="appbar-actions">
            {actions}
            <ResetButton />
          </div>
        </div>
      </header>
      <main className={page}>{children}</main>
    </div>
  )
}
