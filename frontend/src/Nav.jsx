import { useRoute } from './router'

// Three screens, three tabs: taking work in, the route board, and customer contact.
export default function Nav() {
  const route = useRoute()
  const onRoutes = route === '/routes'
  const onRelations = route === '/relations' || route.startsWith('/relations/')
  const onIntake = !onRoutes && !onRelations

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
        href="#/relations"
        className={onRelations ? 'active' : undefined}
        aria-current={onRelations ? 'page' : undefined}
      >
        Customer relations
      </a>
    </nav>
  )
}
