import { useEffect, useRef, useState } from 'react'
import api from '../api/client'
import Toast from '../components/Toast'

export default function Recycle() {
  const videoRef = useRef(null)
  const [detection, setDetection] = useState(null)
  const [result, setResult] = useState(null)
  const [weight, setWeight] = useState('0.05')
  const [cameraOn, setCameraOn] = useState(false)
  const [lastImage, setLastImage] = useState('')
  const [confirming, setConfirming] = useState(false)
  const [toasts, setToasts] = useState([])
  const notify = (text) => setToasts(t => [...t, { id: Date.now() + Math.random(), text }])

  // Libera la cámara al salir de esta pantalla (nav, atrás, etc.), sin importar cómo se salga.
  useEffect(() => {
    return () => {
      videoRef.current?.srcObject?.getTracks().forEach(t => t.stop())
    }
  }, [])

  const startCamera = async () => {
    const stream = await navigator.mediaDevices.getUserMedia({ video: true })
    videoRef.current.srcObject = stream
    setCameraOn(true)
  }

  const capture = () => {
    const canvas = document.createElement('canvas')
    canvas.width = videoRef.current.videoWidth
    canvas.height = videoRef.current.videoHeight
    canvas.getContext('2d').drawImage(videoRef.current, 0, 0)
    return canvas.toDataURL('image/jpeg', 0.8)
  }

  const detect = async () => {
    const image = capture()
    setLastImage(image)
    setError('')
    setDetection(null)
    try {
      const { data } = await api.post('/recycling/detect', { image })
      setDetection(data.data)
      setResult(null)
    } catch (e) {
      setError(e.response?.data?.message || 'No se pudo identificar. Acerca el objeto y vuelve a intentar.')
    }
  }

  const [error, setError] = useState('')

  const confirm = async () => {
    if (confirming) return
    setConfirming(true)
    setError('')
    try {
      const { data } = await api.post('/recycling', {
        material: detection.material,
        weight: parseFloat(weight),
        confidence: detection.confidence,
        image: lastImage
      })
      setResult(data.data)
      data.data.achievements?.forEach(a => notify(`${a.icono} ¡Insignia desbloqueada! ${a.nombre} (+${a.xp} XP)`))
      data.data.challenges_completed?.forEach(c => notify(`🎯 ¡Reto completado! ${c.nombre} (+${c.xp} XP)`))
      setDetection(null)
    } catch (e) {
      setError(e.response?.data?.message || 'No se pudo registrar')
    } finally {
      setConfirming(false)
    }
  }

  return (
    <div className="max-w-xl mx-auto p-6 space-y-4">
      <Toast toasts={toasts} remove={(id) => setToasts(t => t.filter(x => x.id !== id))} />
      <h1 className="text-2xl font-bold text-eco">♻️ Reciclar</h1>
      <video ref={videoRef} autoPlay className="w-full rounded-2xl bg-black aspect-video" />
      {!cameraOn
        ? <button onClick={startCamera} className="w-full bg-eco text-white rounded-lg py-3 font-semibold">📷 Abrir cámara</button>
        : <button onClick={detect} className="w-full bg-eco text-white rounded-lg py-3 font-semibold">🔍 Detectar residuo</button>}

      {detection && (
        <div className="bg-white rounded-2xl shadow p-5 space-y-3">
          <p className="text-lg">Detectado: <b>{detection.material}</b> ({Math.round(detection.confidence * 100)}%)</p>
          <p className="text-eco font-semibold">👉 {detection.instruccion}</p>
          <label className="block text-sm">Peso aproximado (kg)
            <input className="w-full border rounded-lg p-2 mt-1" value={weight} onChange={e => setWeight(e.target.value)} />
          </label>
          <button onClick={confirm} disabled={confirming} className="w-full bg-eco-dark text-white rounded-lg py-2 font-semibold disabled:opacity-50">
            {confirming ? 'Registrando…' : '✅ Ya lo deposité'}
          </button>
        </div>
      )}

      {error && <p className="text-red-600 bg-red-50 rounded-lg p-3">⚠️ {error}</p>}

      {result && (
        <div className="bg-eco-light/20 border border-eco rounded-2xl p-5">
          <p className="font-bold text-eco">🎉 ¡Reciclaje registrado!</p>
          <p>XP total: {result.xp} · Nivel {result.level} · 🔥 {result.streak} días</p>
          <p>Tu mascota: nivel {result.pet.level}, energía {result.pet.energy}</p>
          <p>🌍 CO₂ evitado acumulado: {result.impact.co2} kg</p>
          {result.challenges_completed?.map(c => (
            <p key={c.nombre} className="mt-2 font-bold">🎯 ¡Reto completado! {c.nombre} (+{c.xp} XP)</p>
          ))}
          {result.achievements?.map(a => (
            <p key={a.nombre} className="mt-1 font-bold">{a.icono} ¡Insignia desbloqueada! {a.nombre} (+{a.xp} XP)</p>
          ))}
        </div>
      )}
    </div>
  )
}
