import { useRoute } from './router'

// Two screens, two tabs: taking work in, and the route board.
export default function Nav() {
  const route = useRoute()
  const onRoutes = route === '/routes'

  return (
    <nav className="tabs" aria-label="Sections">
      <a
        href="#/"
        className={onRoutes ? undefined : 'active'}
        aria-current={onRoutes ? undefined : 'page'}
      >
        Intake
      </a>
      <a
        href="#/routes"
        className={onRoutes ? 'active' : undefined}
        aria-current={onRoutes ? 'page' : undefined}
      >
        Routes
      </a>
    </nav>
  )
}
