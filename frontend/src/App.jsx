import DriverMessagePage from './pages/DriverMessagePage'
import DriverMessagesPage from './pages/DriverMessagesPage'
import EntriesPage from './pages/EntriesPage'
import EntryFormPage from './pages/EntryFormPage'
import NewDriverMessagePage from './pages/NewDriverMessagePage'
import NewOutboundMessagePage from './pages/NewOutboundMessagePage'
import OutboundMessagePage from './pages/OutboundMessagePage'
import RelationsPage from './pages/RelationsPage'
import RoutesPage from './pages/RoutesPage'
import { useRoute } from './router'

function App() {
  const route = useRoute()
  const edit = route.match(/^\/entries\/(\d+)$/)
  const outbound = route.match(/^\/relations\/outbound\/(\d+)$/)
  const driverMessage = route.match(/^\/driver-messages\/(\d+)$/)

  if (edit) {
    // Keyed by id so switching between entries rebuilds the form state.
    return <EntryFormPage key={edit[1]} entryId={Number(edit[1])} />
  }
  if (outbound) {
    return (
      <OutboundMessagePage
        key={outbound[1]}
        messageId={Number(outbound[1])}
      />
    )
  }
  if (driverMessage) {
    return (
      <DriverMessagePage
        key={driverMessage[1]}
        messageId={Number(driverMessage[1])}
      />
    )
  }
  if (route === '/relations/outbound/new') return <NewOutboundMessagePage />
  if (route === '/driver-messages/new') return <NewDriverMessagePage />
  if (route === '/new') return <EntryFormPage />
  if (route === '/routes') return <RoutesPage />
  if (route === '/driver-messages') return <DriverMessagesPage />
  if (route === '/relations') return <RelationsPage />

  return <EntriesPage />
}

export default App
