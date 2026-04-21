import { Routes, Route, Navigate } from 'react-router-dom'
import { Layout } from './components/Layout'
import Dashboard from './pages/Dashboard'
import Enterprises from './pages/Enterprises'
import Keywords from './pages/Keywords'
import Tasks from './pages/Tasks'
import Platforms from './pages/Platforms'
import Reports from './pages/Reports'
import Settings from './pages/Settings'

function App() {
  return (
    <Layout>
      <Routes>
        <Route path="/" element={<Navigate to="/dashboard" replace />} />
        <Route path="/dashboard" element={<Dashboard />} />
        <Route path="/enterprises" element={<Enterprises />} />
        <Route path="/keywords" element={<Keywords />} />
        <Route path="/tasks" element={<Tasks />} />
        <Route path="/platforms" element={<Platforms />} />
        <Route path="/reports" element={<Reports />} />
        <Route path="/settings" element={<Settings />} />
      </Routes>
    </Layout>
  )
}

export default App
