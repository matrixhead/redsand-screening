import EntriesPage from './pages/EntriesPage'
import EntryFormPage from './pages/EntryFormPage'
import RelationsPage from './pages/RelationsPage'
import RoutesPage from './pages/RoutesPage'
import { useRoute } from './router'

function App() {
  const route = useRoute()
  const edit = route.match(/^\/entries\/(\d+)$/)

  if (edit) {
    // Keyed by id so switching between entries rebuilds the form state.
    return <EntryFormPage key={edit[1]} entryId={Number(edit[1])} />
  }
  if (route === '/new') return <EntryFormPage />
  if (route === '/routes') return <RoutesPage />
  if (route === '/relations') return <RelationsPage />

  return <EntriesPage />
}

export default App
