import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import api from '../api/client'

export default function Login() {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const nav = useNavigate()

  const submit = async (e) => {
    e.preventDefault()
    try {
      const { data } = await api.post('/auth/login', { email, password })
      localStorage.setItem('access', data.access)
      localStorage.setItem('refresh', data.refresh)
      nav('/')
    } catch {
      setError('Correo o contraseña incorrectos')
    }
  }

  return (
    <div className="flex items-center justify-center min-h-screen">
      <form onSubmit={submit} className="bg-white p-8 rounded-2xl shadow-lg w-80 space-y-4">
        <h1 className="text-2xl font-bold text-eco text-center">🌱 EcoVision</h1>
        {error && <p className="text-red-600 text-sm">{error}</p>}
        <input className="w-full border rounded-lg p-2" placeholder="Correo" value={email} onChange={e => setEmail(e.target.value)} />
        <input className="w-full border rounded-lg p-2" type="password" placeholder="Contraseña" value={password} onChange={e => setPassword(e.target.value)} />
        <button className="w-full bg-eco text-white rounded-lg py-2 font-semibold">Ingresar</button>
        <p className="text-sm text-center">¿Sin cuenta? <Link className="text-eco font-semibold" to="/register">Regístrate</Link></p>
      </form>
    </div>
  )
}
