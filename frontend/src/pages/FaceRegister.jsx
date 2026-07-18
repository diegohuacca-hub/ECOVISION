import { useEffect, useRef, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../api/client'

export default function FaceRegister() {
  const videoRef = useRef(null)
  const [cameraOn, setCameraOn] = useState(false)
  const [status, setStatus] = useState(null)
  const nav = useNavigate()

  // Libera la cámara al salir de esta pantalla (Omitir, nav, atrás) si aún no se había detenido.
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

  const register = async () => {
    setStatus('loading')
    try {
      await api.post('/face/register', { image: capture() })
      setStatus('ok')
      videoRef.current.srcObject?.getTracks().forEach(t => t.stop())
      setTimeout(() => nav('/'), 1500)
    } catch (e) {
      setStatus(e.response?.data?.message || 'No se pudo registrar el rostro')
    }
  }

  return (
    <div className="max-w-md mx-auto p-6 space-y-4 text-center">
      <h1 className="text-2xl font-bold text-eco">📸 Registro facial</h1>
      <p className="text-gray-600 text-sm">Registra tu rostro para identificarte automáticamente en los puntos de reciclaje. Asegúrate de estar solo y con buena luz.</p>
      <video ref={videoRef} autoPlay className="w-full rounded-2xl bg-black aspect-video" />
      {!cameraOn
        ? <button onClick={startCamera} className="w-full bg-eco text-white rounded-lg py-3 font-semibold">📷 Abrir cámara</button>
        : <button onClick={register} disabled={status === 'loading'} className="w-full bg-eco text-white rounded-lg py-3 font-semibold disabled:opacity-50">
            {status === 'loading' ? 'Procesando…' : '✅ Capturar y registrar'}
          </button>}
      {status === 'ok' && <p className="text-eco font-semibold">🎉 ¡Rostro registrado! Redirigiendo…</p>}
      {status && status !== 'ok' && status !== 'loading' && <p className="text-red-600">{status}</p>}
      <button onClick={() => nav('/')} className="text-sm text-gray-400">Omitir por ahora</button>
    </div>
  )
}
