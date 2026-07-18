import { useEffect, useState } from 'react'
import api from '../api/client'

export default function Institution() {
  const [role, setRole] = useState(null)
  const [d, setD] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    api.get('/users/me').then(({ data }) => {
      const rol = data.data.rol
      setRole(rol)
      const url = rol === 'ADMIN' ? '/admin/dashboard' : '/teacher/dashboard'
      api.get(url).then(r => setD(r.data.data)).catch(e => setError(e.response?.data?.message || 'Sin acceso'))
    })
  }, [])

  if (error) return <p className="p-8 text-red-600">{error}</p>
  if (!d) return <p className="p-8">Cargando…</p>

  if (role === 'ADMIN') return (
    <div className="max-w-4xl mx-auto p-6 space-y-6">
      <h1 className="text-2xl font-bold text-eco">🏛️ Dashboard institucional — TECSUP</h1>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <Card title="Estudiantes" value={d.usuarios} icon="👥" />
        <Card title="Reciclajes" value={d.reciclajes} icon="♻️" />
        <Card title="Kilos" value={`${d.peso_total} kg`} icon="⚖️" />
        <Card title="CO₂ evitado" value={`${d.co2} kg`} icon="🌍" />
      </div>
      <div className="grid md:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl shadow p-6">
          <h2 className="font-bold text-eco mb-3">Por material</h2>
          {d.por_material.map(m => <p key={m.material}>♻️ {m.material}: <b>{m.total}</b> ({m.kilos.toFixed(1)} kg)</p>)}
        </div>
        <div className="bg-white rounded-2xl shadow p-6">
          <h2 className="font-bold text-eco mb-3">Competencia por carrera</h2>
          {d.por_carrera.map((c, i) => <p key={c.carrera}>{['🥇','🥈','🥉'][i] || '▫️'} {c.carrera}: <b>{c.xp} XP</b></p>)}
          <h2 className="font-bold text-eco mt-4 mb-2">Campañas</h2>
          {d.campanas.map(c => (
            <div key={c.nombre} className="mb-2">
              <p className="text-sm">{c.nombre} — {c.avance}/{c.meta}</p>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div className="bg-eco h-2 rounded-full" style={{ width: `${Math.min(100, (c.avance / c.meta) * 100)}%` }} />
              </div>
            </div>
          ))}
          {!d.campanas.length && <p className="text-gray-400 text-sm">Sin campañas registradas.</p>}
        </div>
      </div>
      <p className="text-xs text-gray-400">💧 Agua ahorrada: {d.agua} L · ⚡ Energía: {d.energia} kWh</p>
    </div>
  )

  return (
    <div className="max-w-2xl mx-auto p-6 space-y-6">
      <h1 className="text-2xl font-bold text-eco">👨‍🏫 Mi salón: {d.salon}</h1>
      <div className="grid grid-cols-3 gap-4">
        <Card title="Alumnos" value={d.alumnos} icon="👥" />
        <Card title="Kilos" value={`${d.peso_total}`} icon="⚖️" />
        <Card title="CO₂" value={`${d.co2} kg`} icon="🌍" />
      </div>
      <div className="bg-white rounded-2xl shadow p-6">
        <h2 className="font-bold text-eco mb-3">Ranking del salón</h2>
        {d.ranking.map(r => (
          <div key={r.pos} className="flex justify-between border-b py-2">
            <span>#{r.pos} {r.name}</span>
            <span>{r.xp} XP · 🔥 {r.racha}</span>
          </div>
        ))}
      </div>
    </div>
  )
}

function Card({ title, value, icon }) {
  return (
    <div className="bg-white rounded-2xl shadow p-4 text-center">
      <div className="text-2xl">{icon}</div>
      <div className="text-xl font-bold">{value}</div>
      <div className="text-xs text-gray-500">{title}</div>
    </div>
  )
}
