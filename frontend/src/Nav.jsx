import { useRoute } from './router'

// Four screens, four tabs: taking work in, the route board, driver messages,
// and customer contact.
export default function Nav() {
  const route = useRoute()
  const onRoutes = route === '/routes'
  const onDrivers =
    route === '/driver-messages' || route.startsWith('/driver-messages/')
  const onRelations = route === '/relations' || route.startsWith('/relations/')
  const onIntake = !onRoutes && !onDrivers && !onRelations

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
        href="#/driver-messages"
        className={onDrivers ? 'active' : undefined}
        aria-current={onDrivers ? 'page' : undefined}
      >
        Driver messages
      </a>
      <a
        href="#/relations"
        className={onRelations ? 'active' : undefined}
        aria-current={onRelations ? 'page' : undefined}
      >
        Customer relations
      </a>
    </nav>
  )
}
