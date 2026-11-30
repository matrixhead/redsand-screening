import DriverMessagePage from './pages/DriverMessagePage'
import EntriesPage from './pages/EntriesPage'
import EntryFormPage from './pages/EntryFormPage'
import MessagesPage from './pages/MessagesPage'
import NewDriverMessagePage from './pages/NewDriverMessagePage'
import NewOutboundMessagePage from './pages/NewOutboundMessagePage'
import OutboundMessagePage from './pages/OutboundMessagePage'
import RoutesPage from './pages/RoutesPage'
import { useRoute } from './router'

function App() {
  const route = useRoute()
  const edit = route.match(/^\/entries\/(\d+)$/)
  const customerMessage = route.match(/^\/messages\/customer\/(\d+)$/)
  const driverMessage = route.match(/^\/messages\/driver\/(\d+)$/)

  if (edit) {
    // Keyed by id so switching between entries rebuilds the form state.
    return <EntryFormPage key={edit[1]} entryId={Number(edit[1])} />
  }
  if (customerMessage) {
    return (
      <OutboundMessagePage
        key={customerMessage[1]}
        messageId={Number(customerMessage[1])}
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
  if (route === '/messages/new/customer') return <NewOutboundMessagePage />
  if (route === '/messages/new/driver') return <NewDriverMessagePage />
  if (route === '/new') return <EntryFormPage />
  if (route === '/routes') return <RoutesPage />
  if (route === '/messages') return <MessagesPage />

  return <EntriesPage />
}

export default App
