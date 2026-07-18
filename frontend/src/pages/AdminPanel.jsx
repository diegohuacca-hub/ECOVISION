import { useEffect, useState } from 'react'
import api from '../api/client'

const TABS = ['Materiales', 'Factores', 'Retos', 'Usuarios', 'Configuración']

export default function AdminPanel() {
  const [tab, setTab] = useState('Materiales')
  const [msg, setMsg] = useState('')
  const flash = (t) => { setMsg(t); setTimeout(() => setMsg(''), 2500) }

  return (
    <div className="max-w-4xl mx-auto p-6 space-y-4">
      <h1 className="text-2xl font-bold text-eco">⚙️ Panel de administración</h1>
      {msg && <p className="bg-eco-light/30 text-eco-dark rounded-lg p-2 text-sm">{msg}</p>}
      <div className="flex gap-2 flex-wrap">
        {TABS.map(t => (
          <button key={t} onClick={() => setTab(t)}
            className={`px-4 py-2 rounded-lg text-sm font-semibold ${tab === t ? 'bg-eco text-white' : 'bg-white shadow'}`}>
            {t}
          </button>
        ))}
      </div>
      {tab === 'Materiales' && <Materials flash={flash} />}
      {tab === 'Factores' && <Factors flash={flash} />}
      {tab === 'Retos' && <Challenges flash={flash} />}
      {tab === 'Usuarios' && <Users flash={flash} />}
      {tab === 'Configuración' && <Config flash={flash} />}
    </div>
  )
}

const FORM_VACIO = {
  nombre: '', color_contenedor: 'amarillo', puntos_base: 10,
  co2_kg: '', agua_l: '', energia_kwh: '',
}

function Materials({ flash }) {
  const [items, setItems] = useState([])
  const [form, setForm] = useState(FORM_VACIO)
  const load = () => api.get('/materials').then(r => setItems(r.data.data))
  useEffect(load, [])

  const create = async () => {
    try {
      await api.post('/materials', form)
      flash('Material creado'); setForm(FORM_VACIO); load()
    } catch (e) {
      flash(e.response?.data?.message || 'No se pudo crear el material')
    }
  }
  return (
    <div className="bg-white rounded-2xl shadow p-6 space-y-3">
      {items.map(m => (
        <div key={m.id} className="flex justify-between border-b py-2 text-sm">
          <span>♻️ <b>{m.nombre}</b> · contenedor {m.color_contenedor}
            {m.factor
              ? <span className="text-gray-400"> · {m.factor.co2} kg CO₂/kg</span>
              : <span className="text-red-500"> · ⚠️ sin factor ambiental, ve a la pestaña Factores</span>}
          </span>
          <span>{m.puntos_base} pts
            <button className="ml-3 text-red-500" onClick={async () => { await api.delete(`/materials/${m.id}`); flash('Eliminado'); load() }}>🗑️</button>
          </span>
        </div>
      ))}
      <div className="grid grid-cols-2 md:grid-cols-3 gap-2 pt-2">
        <input className="border rounded-lg p-2" placeholder="Nuevo material" value={form.nombre} onChange={e => setForm({ ...form, nombre: e.target.value })} />
        <input className="border rounded-lg p-2" placeholder="Contenedor" value={form.color_contenedor} onChange={e => setForm({ ...form, color_contenedor: e.target.value })} />
        <input className="border rounded-lg p-2" type="number" placeholder="Puntos" value={form.puntos_base} onChange={e => setForm({ ...form, puntos_base: e.target.value })} />
        <input className="border rounded-lg p-2" type="number" step="0.01" placeholder="CO₂ kg/kg" value={form.co2_kg} onChange={e => setForm({ ...form, co2_kg: e.target.value })} />
        <input className="border rounded-lg p-2" type="number" step="0.01" placeholder="Agua L/kg" value={form.agua_l} onChange={e => setForm({ ...form, agua_l: e.target.value })} />
        <input className="border rounded-lg p-2" type="number" step="0.01" placeholder="Energía kWh/kg" value={form.energia_kwh} onChange={e => setForm({ ...form, energia_kwh: e.target.value })} />
      </div>
      <button onClick={create} className="w-full bg-eco text-white rounded-lg py-2 font-semibold">＋ Crear material</button>
    </div>
  )
}

function Factors({ flash }) {
  const [items, setItems] = useState([])
  // Se carga desde /materials (no /environment/factors) para que también
  // aparezcan materiales sin factor todavía y se puedan reparar aquí (RN-07).
  const load = () => api.get('/materials').then(r => setItems(r.data.data.map(m => ({
    material_id: m.id, material: m.nombre,
    co2_kg: m.factor?.co2 ?? '', agua_l: m.factor?.agua ?? '', energia_kwh: m.factor?.energia ?? '',
  }))))
  useEffect(load, [])
  const save = async (f) => {
    try {
      await api.put('/environment/factors', f)
      flash('Factor actualizado'); load()
    } catch (e) {
      flash(e.response?.data?.message || 'No se pudo guardar el factor')
    }
  }
  const set = (i, k, v) => setItems(items.map((f, j) => j === i ? { ...f, [k]: v } : f))
  return (
    <div className="bg-white rounded-2xl shadow p-6 space-y-2 text-sm">
      <div className="grid grid-cols-5 font-semibold text-gray-500"><span>Material</span><span>CO₂/kg</span><span>Agua L/kg</span><span>kWh/kg</span><span></span></div>
      {items.map((f, i) => (
        <div key={f.material_id} className="grid grid-cols-5 gap-2 items-center">
          <span>{f.material}{f.co2_kg === '' && <span className="text-red-500" title="Sin factor todavía"> ⚠️</span>}</span>
          <input className="border rounded p-1" value={f.co2_kg} onChange={e => set(i, 'co2_kg', e.target.value)} />
          <input className="border rounded p-1" value={f.agua_l} onChange={e => set(i, 'agua_l', e.target.value)} />
          <input className="border rounded p-1" value={f.energia_kwh} onChange={e => set(i, 'energia_kwh', e.target.value)} />
          <button onClick={() => save(f)} className="bg-eco text-white rounded-lg py-1">Guardar</button>
        </div>
      ))}
    </div>
  )
}

const RETO_VACIO = { nombre: '', descripcion: '', objetivo: 5, tipo: 'CANTIDAD', material: 'PET', fecha_inicio: '', fecha_fin: '', recompensa_xp: 100 }

function Challenges({ flash }) {
  const [form, setForm] = useState(RETO_VACIO)
  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value })
  const create = async () => {
    try {
      await api.post('/challenges/create', form)
      flash('Reto creado 🎯'); setForm(RETO_VACIO)
    } catch (e) {
      flash(e.response?.data?.message || 'No se pudo crear el reto')
    }
  }
  return (
    <div className="bg-white rounded-2xl shadow p-6 grid md:grid-cols-2 gap-3 text-sm">
      <input className="border rounded-lg p-2" placeholder="Nombre del reto" value={form.nombre} onChange={set('nombre')} />
      <input className="border rounded-lg p-2" placeholder="Material (opcional)" value={form.material} onChange={set('material')} />
      <input className="border rounded-lg p-2 md:col-span-2" placeholder="Descripción" value={form.descripcion} onChange={set('descripcion')} />
      <label>Tipo
        <select className="border rounded-lg p-2 w-full" value={form.tipo} onChange={set('tipo')}>
          <option value="CANTIDAD">Cantidad de reciclajes</option>
          <option value="PESO">Peso acumulado</option>
        </select>
      </label>
      <label>Objetivo ({form.tipo === 'PESO' ? 'gramos' : 'reciclajes'})
        <input className="border rounded-lg p-2 w-full" type="number" value={form.objetivo} onChange={set('objetivo')} />
      </label>
      <label>Recompensa XP <input className="border rounded-lg p-2 w-full" type="number" value={form.recompensa_xp} onChange={set('recompensa_xp')} /></label>
      <label>Inicio <input className="border rounded-lg p-2 w-full" type="date" value={form.fecha_inicio} onChange={set('fecha_inicio')} /></label>
      <label>Fin <input className="border rounded-lg p-2 w-full" type="date" value={form.fecha_fin} onChange={set('fecha_fin')} /></label>
      <button onClick={create} className="bg-eco text-white rounded-lg py-2 md:col-span-2 font-semibold">Crear reto</button>
    </div>
  )
}

function Users({ flash }) {
  const [items, setItems] = useState([])
  const [careers, setCareers] = useState([])
  const load = () => api.get('/admin/users').then(r => setItems(r.data.data))
  useEffect(() => { load(); api.get('/careers').then(r => setCareers(r.data.data)) }, [])

  const update = async (u, body, mensaje) => {
    try {
      await api.put(`/admin/users/${u.id}`, body)
      flash(mensaje); load()
    } catch (e) {
      flash(e.response?.data?.message || 'No se pudo actualizar el usuario')
    }
  }
  const changeRol = (u, rol) => update(u, { rol }, `${u.email} → ${rol}`)
  const changeCarrera = (u, carrera_id) => update(u, { carrera_id: carrera_id || null, salon_id: null }, `${u.email}: carrera actualizada`)
  const changeSalon = (u, salon_id) => update(u, { salon_id: salon_id || null }, `${u.email}: salón actualizado`)

  return (
    <div className="bg-white rounded-2xl shadow p-6 space-y-2 text-sm">
      {items.map(u => {
        const salones = careers.find(c => c.id === u.carrera_id)?.salones || []
        return (
          <div key={u.id} className="flex flex-wrap justify-between items-center gap-2 border-b py-2">
            <span>{u.nombre || u.email} <span className="text-gray-400">({u.email})</span></span>
            <div className="flex gap-2">
              <select value={u.carrera_id || ''} onChange={e => changeCarrera(u, e.target.value)} className="border rounded-lg p-1">
                <option value="">Sin carrera</option>
                {careers.map(c => <option key={c.id} value={c.id}>{c.nombre}</option>)}
              </select>
              <select value={u.salon_id || ''} onChange={e => changeSalon(u, e.target.value)} disabled={!salones.length} className="border rounded-lg p-1 disabled:opacity-50">
                <option value="">Sin salón</option>
                {salones.map(s => <option key={s.id} value={s.id}>{s.nombre}</option>)}
              </select>
              <select value={u.rol} onChange={e => changeRol(u, e.target.value)} className="border rounded-lg p-1">
                <option>ESTUDIANTE</option><option>DOCENTE</option><option>ADMIN</option>
              </select>
            </div>
          </div>
        )
      })}
    </div>
  )
}

function Config({ flash }) {
  const [items, setItems] = useState([])
  const load = () => api.get('/admin/config').then(r => setItems(r.data.data))
  useEffect(load, [])
  const set = (i, v) => setItems(items.map((c, j) => j === i ? { ...c, valor: v } : c))
  const save = async (c) => { await api.put('/admin/config', c); flash(`${c.clave} guardado`) }
  return (
    <div className="bg-white rounded-2xl shadow p-6 space-y-3 text-sm">
      {items.map((c, i) => (
        <div key={c.clave} className="flex items-center gap-3">
          <div className="flex-1"><b>{c.clave}</b><p className="text-gray-400 text-xs">{c.descripcion}</p></div>
          <input className="border rounded-lg p-2 w-28" value={c.valor} onChange={e => set(i, e.target.value)} />
          <button onClick={() => save(c)} className="bg-eco text-white rounded-lg px-4 py-2">Guardar</button>
        </div>
      ))}
    </div>
  )
}
