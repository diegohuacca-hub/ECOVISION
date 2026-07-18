import { useEffect, useState } from 'react'
import api from '../api/client'
import EcoPet from '../components/EcoPet'

export default function Dashboard() {
  const [d, setD] = useState(null)
  const [pet, setPet] = useState(null)
  const [inventory, setInventory] = useState([])
  const [recs, setRecs] = useState([])

  const load = () => {
    api.get('/dashboard').then(r => setD(r.data.data))
    api.get('/pets').then(r => setPet(r.data.data))
    api.get('/pets/inventory').then(r => setInventory(r.data.data))
    api.get('/recommendations').then(r => setRecs(r.data.data))
  }
  useEffect(load, [])

  const toggle = async (item) => {
    if (!item.desbloqueado) return
    await api.put('/pets/accessory', { item_id: item.id })
    load()
  }

  if (!d || !pet) return <p className="p-8">Cargando…</p>

  return (
    <div className="max-w-4xl mx-auto p-6 space-y-6">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <Card title="Nivel" value={d.level} icon="⭐" />
        <Card title="XP" value={d.xp} icon="⚡" />
        <Card title="Racha" value={`${d.streak} días`} icon="🔥" />
        <Card title="CO₂ evitado" value={`${d.impact.co2} kg`} icon="🌍" />
      </div>

      <div className="grid md:grid-cols-2 gap-6">
        <div className="bg-white rounded-2xl shadow p-6 text-center">
          <h2 className="font-bold text-eco mb-1">Tu mascota: {pet.name}</h2>
          <EcoPet state={pet.state} level={pet.level} accessories={pet.accessories} />
          <p className="text-sm text-gray-600">Nivel {pet.level} · {pet.state.toLowerCase()} · Energía {pet.energy}/100</p>
          <div className="w-full bg-gray-200 rounded-full h-3 mt-2">
            <div className="bg-eco-light h-3 rounded-full transition-all" style={{ width: `${pet.energy}%` }} />
          </div>
          <h3 className="font-semibold text-eco mt-4 mb-2 text-sm">Accesorios</h3>
          <div className="flex justify-center gap-2 flex-wrap">
            {inventory.map(i => (
              <button key={i.id} onClick={() => toggle(i)} title={i.desbloqueado ? i.nombre : `Nivel ${i.nivel_requerido}`}
                className={`text-2xl p-2 rounded-xl border-2 transition
                  ${i.equipado ? 'border-eco bg-eco-light/30' : 'border-gray-200'}
                  ${!i.desbloqueado ? 'opacity-30 grayscale cursor-not-allowed' : 'hover:border-eco'}`}>
                {i.desbloqueado ? i.icono : '🔒'}
              </button>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-2xl shadow p-6">
          <h2 className="font-bold text-eco mb-3">Impacto ambiental</h2>
          <p>💧 Agua ahorrada: <b>{d.impact.water} L</b></p>
          <p>⚡ Energía ahorrada: <b>{d.impact.energy} kWh</b></p>
          <h3 className="font-semibold mt-4 mb-1">Materiales reciclados</h3>
          {Object.entries(d.materials).map(([m, n]) => <p key={m}>♻️ {m}: {n}</p>)}
          {!Object.keys(d.materials).length && <p className="text-gray-400 text-sm">Aún no reciclas. ¡Empieza hoy!</p>}
        </div>
      </div>

      <div className="bg-white rounded-2xl shadow p-6">
        <h2 className="font-bold text-eco mb-2">Recomendaciones del Agente</h2>
        {recs.map((r, i) => <p key={i}>💡 <b>{r.title}:</b> {r.description}</p>)}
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
