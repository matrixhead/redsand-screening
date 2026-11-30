import { useRoute } from './router'

// Three screens, three tabs: taking work in, the route board, and the two
// sides of the line kept apart inside one messages page.
export default function Nav() {
  const route = useRoute()
  const onRoutes = route === '/routes'
  const onMessages = route === '/messages' || route.startsWith('/messages/')
  const onIntake = !onRoutes && !onMessages

  return (
    <nav className="tabs" aria-label="Sections">
      <a
        href="#/"
        className={onIntake ? 'active' : undefined}
        aria-current={onIntake ? 'page' : undefined}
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
      <a
        href="#/messages"
        className={onMessages ? 'active' : undefined}
        aria-current={onMessages ? 'page' : undefined}
      >
        Messages
      </a>
    </nav>
  )
}
