import { useEffect, useRef, useState } from 'react'
import api from '../api/client'

export default function Kiosk() {
  const videoRef = useRef(null)
  const [user, setUser] = useState(null)
  const [detection, setDetection] = useState(null)
  const [error, setError] = useState('')
  const [isCameraActive, setIsCameraActive] = useState(false)
  const isProcessingRef = useRef(false)

  // Iniciar la cámara al montar y limpiar al desmontar
  useEffect(() => {
    let streamInstance = null

    const startCamera = async () => {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ video: true })
        streamInstance = stream
        if (videoRef.current) {
          videoRef.current.srcObject = stream
          setIsCameraActive(true)
          setError('')
        }
      } catch (err) {
        console.error("Error al acceder a la cámara:", err)
        setError('No se pudo acceder a la cámara. Verifica los permisos.')
      }
    }

    startCamera()

    return () => {
      if (streamInstance) {
        streamInstance.getTracks().forEach(t => t.stop())
      }
    }
  }, [])

  // Bucle de escaneo cada 1 segundo cuando la cámara está activa
  useEffect(() => {
    let intervalId = null

    if (isCameraActive) {
      intervalId = setInterval(async () => {
        if (isProcessingRef.current) return
        isProcessingRef.current = true

        try {
          if (!videoRef.current || videoRef.current.videoWidth === 0) {
            isProcessingRef.current = false
            return
          }

          const canvas = document.createElement('canvas')
          canvas.width = videoRef.current.videoWidth
          canvas.height = videoRef.current.videoHeight
          const ctx = canvas.getContext('2d')
          ctx.drawImage(videoRef.current, 0, 0)
          const image = canvas.toDataURL('image/jpeg', 0.8)

          // 1. Identificación facial (promesa independiente)
          const facePromise = api.post('/face/verify', { image })
            .then(({ data }) => {
              localStorage.setItem('access', data.data.access)
              localStorage.setItem('refresh', data.data.refresh)
              setUser(data.data)
              setError('')
            })
            .catch(err => {
              // Si falla la identificación, limpiamos el usuario de la pantalla
              setUser(null)
              const errMsg = err.response?.data?.message || 'Buscando rostro...'
              if (errMsg !== 'Usuario no identificado') {
                setError(errMsg)
              }
            })

          // 2. Detección de residuo (promesa independiente)
          const wastePromise = api.post('/recycling/detect', { image })
            .then(({ data }) => {
              setDetection(data.data)
            })
            .catch(() => {
              setDetection(null)
            })

          // Ejecutar ambas llamadas en paralelo
          await Promise.all([facePromise, wastePromise])
        } catch (e) {
          console.error("Error en el ciclo de escaneo autónomo:", e)
        } finally {
          isProcessingRef.current = false
        }
      }, 1000)
    }

    return () => {
      if (intervalId) clearInterval(intervalId)
    }
  }, [isCameraActive])

  return (
    <div className="max-w-md mx-auto p-6 space-y-4 text-center">
      <h1 className="text-2xl font-bold text-eco">🖥️ Punto de reciclaje automático</h1>
      <p className="text-gray-600 text-sm">Escaneo en tiempo real: colócate frente a la cámara y coloca el residuo en la zona derecha.</p>
      
      {/* Contenedor del video con las zonas guía superpuestas */}
      <div className="relative w-full rounded-2xl overflow-hidden bg-black aspect-video border border-gray-800 shadow-inner">
        <video ref={videoRef} autoPlay playsInline muted className="w-full h-full object-cover" />

        {/* Guía: Zona del Residuo (Derecha) */}
        <div className="absolute top-[12%] right-[8%] w-[38%] h-[76%] border-2 border-dashed border-blue-400 rounded-2xl flex flex-col items-center justify-between p-2 bg-blue-400/10 pointer-events-none transition-all duration-300">
          <span className="bg-blue-500 text-white text-[10px] px-2 py-0.5 rounded-full font-bold uppercase tracking-wider">♻️ Residuo</span>
          <span className="text-[10px] text-blue-200 font-semibold text-center leading-tight bg-black/45 px-1.5 py-0.5 rounded">Coloca el residuo aquí</span>
        </div>
      </div>

      {/* Indicador de estado de escaneo */}
      {isCameraActive && (
        <div className="flex items-center justify-center gap-2 text-xs font-semibold text-eco py-1">
          <span className="relative flex h-2.5 w-2.5">
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-eco opacity-75"></span>
            <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-eco"></span>
          </span>
          Escaneando activamente cada segundo...
        </div>
      )}

      {/* Resultados de Detección Desacoplados en Grid (Horizontal) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {/* Tarjeta de Persona */}
        {user ? (
          <div className="bg-emerald-600 text-white rounded-2xl p-5 shadow-sm text-left flex items-start gap-3 min-h-[110px]">
            <div className="text-2xl mt-1">👤</div>
            <div>
              <p className="text-lg font-bold">Persona: {user.name}</p>
              <p className="text-sm opacity-90">Confianza de rostro: {Math.round(user.confidence * 100)}%</p>
              <span className="inline-block mt-2 bg-white/20 text-white text-[10px] px-2.5 py-0.5 rounded-full font-bold">Sesión Activa</span>
            </div>
          </div>
        ) : (
          <div className="bg-zinc-500 text-white rounded-2xl p-5 shadow-sm text-left flex items-start gap-3 min-h-[110px]">
            <div className="text-2xl mt-1 animate-pulse">👤</div>
            <div>
              <p className="text-lg font-bold">Buscando rostro...</p>
              <p className="text-sm opacity-90">Coloca tu rostro frente a la cámara</p>
              {error && error !== 'Buscando rostro...' && <p className="text-[10px] text-red-200 mt-2 bg-black/20 px-2 py-0.5 rounded inline-block">{error}</p>}
            </div>
          </div>
        )}

        {/* Tarjeta de Residuo */}
        {detection ? (
          <div className="bg-green-700 text-white rounded-2xl p-5 shadow-sm text-left flex items-start gap-3 min-h-[110px]">
            <div className="text-2xl mt-1">♻️</div>
            <div>
              <p className="text-lg font-bold">Residuo: {detection.material} ({Math.round(detection.confidence * 100)}%)</p>
              <p className="text-sm opacity-90 mt-1 font-sans">👉 {detection.instruccion}</p>
            </div>
          </div>
        ) : (
          <div className="bg-zinc-400 text-white rounded-2xl p-5 shadow-sm text-left flex items-start gap-3 min-h-[110px]">
            <div className="text-2xl mt-1 animate-pulse">♻️</div>
            <div>
              <p className="text-lg font-bold">Buscando residuo...</p>
              <p className="text-sm opacity-90">Coloca el residuo en la zona derecha para escanearlo</p>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
