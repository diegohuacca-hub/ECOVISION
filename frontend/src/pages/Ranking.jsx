import { useEffect, useState } from 'react'
import api from '../api/client'

export default function Ranking() {
  const [rows, setRows] = useState([])
  const [challenges, setChallenges] = useState([])

  useEffect(() => {
    api.get('/ranking/general').then(r => setRows(r.data.data))
    api.get('/challenges').then(r => setChallenges(r.data.data))
  }, [])

  return (
    <div className="max-w-2xl mx-auto p-6 space-y-6">
      <div className="bg-white rounded-2xl shadow p-6">
        <h1 className="text-2xl font-bold text-eco mb-4">🏆 Ranking TECSUP</h1>
        {rows.map(r => (
          <div key={r.pos} className="flex justify-between border-b py-2">
            <span>{r.pos <= 3 ? ['🥇', '🥈', '🥉'][r.pos - 1] : `#${r.pos}`} {r.name}</span>
            <span className="font-semibold">{r.xp} XP · Nv {r.level}</span>
          </div>
        ))}
      </div>
      <div className="bg-white rounded-2xl shadow p-6">
        <h2 className="text-xl font-bold text-eco mb-3">🎯 Retos activos</h2>
        {challenges.map(c => (
          <div key={c.id} className="mb-3">
            <p className="font-semibold">{c.nombre} {c.completado && '✅'}</p>
            <p className="text-sm text-gray-500">{c.descripcion} · Recompensa {c.recompensa_xp} XP</p>
            <div className="w-full bg-gray-200 rounded-full h-2 mt-1">
              <div className="bg-eco h-2 rounded-full" style={{ width: `${Math.min(100, (c.avance / c.objetivo) * 100)}%` }} />
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
