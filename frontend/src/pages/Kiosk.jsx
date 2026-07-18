import { useEffect, useRef, useState } from 'react'
import api from '../api/client'

export default function Kiosk() {
  const videoRef = useRef(null)
  const [cameraOn, setCameraOn] = useState(false)
  const [user, setUser] = useState(null)
  const [error, setError] = useState('')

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

  const identify = async () => {
    setError(''); setUser(null)
    const canvas = document.createElement('canvas')
    canvas.width = videoRef.current.videoWidth
    canvas.height = videoRef.current.videoHeight
    canvas.getContext('2d').drawImage(videoRef.current, 0, 0)
    try {
      const { data } = await api.post('/face/verify', { image: canvas.toDataURL('image/jpeg', 0.8) })
      localStorage.setItem('access', data.data.access)
      localStorage.setItem('refresh', data.data.refresh)
      setUser(data.data)
    } catch (e) {
      setError(e.response?.data?.message || 'Usuario no identificado')
    }
  }

  return (
    <div className="max-w-md mx-auto p-6 space-y-4 text-center">
      <h1 className="text-2xl font-bold text-eco">🖥️ Punto de reciclaje</h1>
      <p className="text-gray-600 text-sm">Modo kiosco: mira a la cámara para identificarte (CU-04).</p>
      <video ref={videoRef} autoPlay className="w-full rounded-2xl bg-black aspect-video" />
      {!cameraOn
        ? <button onClick={startCamera} className="w-full bg-eco text-white rounded-lg py-3 font-semibold">📷 Abrir cámara</button>
        : <button onClick={identify} className="w-full bg-eco text-white rounded-lg py-3 font-semibold">👤 Identificarme</button>}
      {user && (
        <div className="bg-eco-light/20 border border-eco rounded-2xl p-5">
          <p className="text-xl font-bold text-eco">¡Hola, {user.name}! 👋</p>
          <p className="text-sm text-gray-600">Confianza: {Math.round(user.confidence * 100)}% · Sesión abierta</p>
        </div>
      )}
      {error && <p className="text-red-600">{error}</p>}
    </div>
  )
}
