import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../api/client'

export default function Register() {
  const [form, setForm] = useState({ first_name: '', last_name: '', email: '', password: '', carrera: '', salon: '' })
  const [careers, setCareers] = useState([])
  const [error, setError] = useState('')
  const nav = useNavigate()
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })

  useEffect(() => {
    api.get('/careers').then(r => setCareers(r.data.data)).catch(() => {})
  }, [])

  const setCarrera = (e) => setForm({ ...form, carrera: e.target.value, salon: '' })
  const salones = careers.find(c => c.id === form.carrera)?.salones || []

  const submit = async (e) => {
    e.preventDefault()
    try {
      await api.post('/auth/register', { ...form, carrera: form.carrera || null, salon: form.salon || null })
      const { data } = await api.post('/auth/login', { email: form.email, password: form.password })
      localStorage.setItem('access', data.access)
      localStorage.setItem('refresh', data.refresh)
      nav('/')
    } catch {
      setError('No se pudo crear la cuenta. Revisa los datos.')
    }
  }

  return (
    <div className="flex items-center justify-center min-h-screen">
      <form onSubmit={submit} className="bg-white p-8 rounded-2xl shadow-lg w-80 space-y-3">
        <h1 className="text-xl font-bold text-eco text-center">Crear cuenta</h1>
        {error && <p className="text-red-600 text-sm">{error}</p>}
        <input className="w-full border rounded-lg p-2" placeholder="Nombres" onChange={set('first_name')} />
        <input className="w-full border rounded-lg p-2" placeholder="Apellidos" onChange={set('last_name')} />
        <input className="w-full border rounded-lg p-2" placeholder="Correo" onChange={set('email')} />
        <input className="w-full border rounded-lg p-2" type="password" placeholder="Contraseña" onChange={set('password')} />
        <select className="w-full border rounded-lg p-2 text-gray-600" value={form.carrera} onChange={setCarrera}>
          <option value="">Carrera (opcional)</option>
          {careers.map(c => <option key={c.id} value={c.id}>{c.nombre}</option>)}
        </select>
        {salones.length > 0 && (
          <select className="w-full border rounded-lg p-2 text-gray-600" value={form.salon} onChange={set('salon')}>
            <option value="">Salón (opcional)</option>
            {salones.map(s => <option key={s.id} value={s.id}>{s.nombre}</option>)}
          </select>
        )}
        <button className="w-full bg-eco text-white rounded-lg py-2 font-semibold">Registrarme</button>
      </form>
    </div>
  )
}
