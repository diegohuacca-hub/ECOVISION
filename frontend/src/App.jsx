import { useEffect, useState } from 'react'
import { Routes, Route, Navigate, Link, useNavigate, useLocation } from 'react-router-dom'
import api from './api/client'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import Recycle from './pages/Recycle'
import Chat from './pages/Chat'
import Ranking from './pages/Ranking'
import Tutorial from './pages/Tutorial'
import FaceRegister from './pages/FaceRegister'
import Kiosk from './pages/Kiosk'
import Institution from './pages/Institution'
import AdminPanel from './pages/AdminPanel'

function Protected({ children }) {
  return localStorage.getItem('access') ? children : <Navigate to="/login" />
}

// CU-02: el tutorial solo aparece el primer ingreso
function TutorialGate({ children }) {
  const [checked, setChecked] = useState(false)
  const nav = useNavigate()
  const loc = useLocation()

  useEffect(() => {
    api.get('/users/me').then(({ data }) => {
      if (!data.data.tutorial_visto && loc.pathname !== '/tutorial') nav('/tutorial')
      setChecked(true)
    }).catch(() => setChecked(true))
  }, [])

  return checked ? children : <p className="p-8">Cargando…</p>
}

function Nav() {
  const nav = useNavigate()
  const [role, setRole] = useState(null)
  const logged = !!localStorage.getItem('access')
  useEffect(() => {
    if (logged) api.get('/users/me').then(({ data }) => setRole(data.data.rol)).catch(() => {})
  }, [logged])
  if (!logged) return null
  return (
    <nav className="bg-eco text-white px-6 py-3 flex items-center gap-4 shadow flex-wrap">
      <span className="font-bold text-lg">🌱 EcoVision</span>
      <Link to="/" className="hover:underline">Dashboard</Link>
      <Link to="/reciclar" className="hover:underline">Reciclar</Link>
      <Link to="/chat" className="hover:underline">Agente IA</Link>
      <Link to="/ranking" className="hover:underline">Ranking</Link>
      <Link to="/kiosco" className="hover:underline">Kiosco</Link>
      {(role === 'ADMIN' || role === 'DOCENTE') && <Link to="/institucion" className="hover:underline">Institución</Link>}
      {role === 'ADMIN' && <Link to="/admin" className="hover:underline">Admin</Link>}
      <Link to="/tutorial" className="hover:underline text-sm opacity-80">Ver tutorial</Link>
      <button className="ml-auto text-sm opacity-80" onClick={() => { localStorage.clear(); nav('/login') }}>
        Salir
      </button>
    </nav>
  )
}

export default function App() {
  return (
    <div className="min-h-screen bg-gray-50">
      <Nav />
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/tutorial" element={<Protected><Tutorial /></Protected>} />
        <Route path="/facial" element={<Protected><FaceRegister /></Protected>} />
        <Route path="/kiosco" element={<Kiosk />} />
        <Route path="/institucion" element={<Protected><Institution /></Protected>} />
        <Route path="/admin" element={<Protected><AdminPanel /></Protected>} />
        <Route path="/" element={<Protected><TutorialGate><Dashboard /></TutorialGate></Protected>} />
        <Route path="/reciclar" element={<Protected><TutorialGate><Recycle /></TutorialGate></Protected>} />
        <Route path="/chat" element={<Protected><Chat /></Protected>} />
        <Route path="/ranking" element={<Protected><Ranking /></Protected>} />
      </Routes>
    </div>
  )
}
