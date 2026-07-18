import { useEffect, useRef, useState } from 'react'
import api from '../api/client'
import Toast from '../components/Toast'

export default function Recycle() {
  const videoRef = useRef(null)
  const [user, setUser] = useState(null)
  const [detection, setDetection] = useState(null)
  const [result, setResult] = useState(null)
  const [weight, setWeight] = useState('0.05')
  const [isCameraActive, setIsCameraActive] = useState(false)
  const [lastImage, setLastImage] = useState('')
  const [confirming, setConfirming] = useState(false)
  const [error, setError] = useState('Iniciando cámara...')
  const [faceError, setFaceError] = useState('')
  const [toasts, setToasts] = useState([])
  const isProcessingRef = useRef(false)

  const notify = (text) => setToasts(t => [...t, { id: Date.now() + Math.random(), text }])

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

          const videoWidth = videoRef.current.videoWidth
          const videoHeight = videoRef.current.videoHeight

          // 1. Imagen completa para detección facial
          const faceCanvas = document.createElement('canvas')
          faceCanvas.width = videoWidth
          faceCanvas.height = videoHeight
          const faceCtx = faceCanvas.getContext('2d')
          faceCtx.drawImage(videoRef.current, 0, 0)
          const faceImage = faceCanvas.toDataURL('image/jpeg', 0.8)

          // 2. Imagen recortada para detección de residuo (zona derecha: top-12%, right-8%, width-38%, height-76%)
          const cropX = Math.floor(videoWidth * 0.54)
          const cropY = Math.floor(videoHeight * 0.12)
          const cropWidth = Math.floor(videoWidth * 0.38)
          const cropHeight = Math.floor(videoHeight * 0.76)

          const wasteCanvas = document.createElement('canvas')
          wasteCanvas.width = cropWidth
          wasteCanvas.height = cropHeight
          const wasteCtx = wasteCanvas.getContext('2d')
          wasteCtx.drawImage(
            videoRef.current,
            cropX, cropY, cropWidth, cropHeight,
            0, 0, cropWidth, cropHeight
          )
          const wasteImage = wasteCanvas.toDataURL('image/jpeg', 0.8)
          setLastImage(wasteImage)

          // 1. Identificación facial (promesa independiente con imagen completa)
          const facePromise = api.post('/face/verify', { image: faceImage })
            .then(({ data }) => {
              setUser(data.data)
              setFaceError('')
            })
            .catch(err => {
              setUser(null)
              const errMsg = err.response?.data?.message || 'Buscando rostro...'
              if (errMsg !== 'Usuario no identificado') {
                setFaceError(errMsg)
              } else {
                setFaceError('Buscando rostro...')
              }
            })

          // 2. Detección de residuo (promesa independiente con recorte de la zona del residuo)
          const wastePromise = api.post('/recycling/detect', { image: wasteImage })
            .then(({ data }) => {
              setDetection(data.data)
            })
            .catch(() => {
              setDetection(null)
            })

          // Ejecutar ambas llamadas en paralelo
          await Promise.all([facePromise, wastePromise])
        } catch (e) {
          console.error("Error en el ciclo de escaneo:", e)
        } finally {
          isProcessingRef.current = false
        }
      }, 1000)
    }

    return () => {
      if (intervalId) clearInterval(intervalId)
    }
  }, [isCameraActive])

  // Confirmar el depósito del reciclaje en la base de datos
  const confirm = async () => {
    if (confirming || !detection) return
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
      // Ocultar la pantalla de éxito tras 8 segundos
      setTimeout(() => setResult(null), 8000)
    } catch (e) {
      setError(e.response?.data?.message || 'No se pudo registrar el reciclaje')
    } finally {
      setConfirming(false)
    }
  }

  return (
    <div className="max-w-2xl mx-auto p-6 space-y-6 text-center">
      <Toast toasts={toasts} remove={(id) => setToasts(t => t.filter(x => x.id !== id))} />
      <h1 className="text-3xl font-extrabold text-eco">♻️ Reciclar Residuos</h1>
      <p className="text-gray-600 text-sm max-w-md mx-auto">
        Escaneo inteligente en tiempo real: colócate frente a la cámara y sostén el residuo en la zona azul de la derecha.
      </p>

      {/* Contenedor del video con las zonas guía superpuestas */}
      <div className="relative w-full rounded-2xl overflow-hidden bg-black aspect-video border border-gray-800 shadow-xl max-w-xl mx-auto">
        <video ref={videoRef} autoPlay playsInline muted className="w-full h-full object-cover" />

        {/* Guía: Zona del Residuo (Derecha) */}
        <div className="absolute top-[12%] right-[8%] w-[38%] h-[76%] border-2 border-dashed border-blue-400 rounded-2xl flex flex-col items-center justify-between p-2 bg-blue-400/10 pointer-events-none transition-all duration-300">
          <span className="bg-blue-500 text-white text-[10px] px-2.5 py-0.5 rounded-full font-bold uppercase tracking-wider">♻️ Residuo</span>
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
          Escaneo automático de cámara activo (1s)
        </div>
      )}

      {/* Resultados de Detección Desacoplados en Grid (Horizontal) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 max-w-xl mx-auto">
        {/* Tarjeta de Persona */}
        {user ? (
          <div className="bg-emerald-600 text-white rounded-2xl p-5 shadow-sm text-left flex items-start gap-3 min-h-[110px]">
            <div className="text-2xl mt-1">👤</div>
            <div>
              <p className="text-lg font-bold">Persona: {user.name}</p>
              <p className="text-sm opacity-90">Confianza de rostro: {Math.round(user.confidence * 100)}%</p>
              <span className="inline-block mt-2 bg-white/20 text-white text-[10px] px-2.5 py-0.5 rounded-full font-bold">Identificado</span>
            </div>
          </div>
        ) : (
          <div className="bg-zinc-500 text-white rounded-2xl p-5 shadow-sm text-left flex items-start gap-3 min-h-[110px]">
            <div className="text-2xl mt-1 animate-pulse">👤</div>
            <div>
              <p className="text-lg font-bold">Buscando rostro...</p>
              <p className="text-sm opacity-90">Coloca tu rostro frente a la cámara</p>
              {faceError && faceError !== 'Buscando rostro...' && (
                <p className="text-[10px] text-red-200 mt-2 bg-black/20 px-2 py-0.5 rounded inline-block">{faceError}</p>
              )}
            </div>
          </div>
        )}

        {/* Tarjeta de Residuo */}
        {detection ? (
          <div className="bg-green-700 text-white rounded-2xl p-5 shadow-sm text-left flex flex-col justify-between min-h-[220px]">
            <div className="flex items-start gap-3">
              <div className="text-2xl mt-1">♻️</div>
              <div>
                <p className="text-lg font-bold">Residuo: {detection.material} ({Math.round(detection.confidence * 100)}%)</p>
                <p className="text-xs opacity-90 mt-0.5">👉 {detection.instruccion}</p>
              </div>
            </div>
            
            {/* Formulario de Confirmación de Depósito */}
            <div className="border-t border-white/20 pt-3 mt-3 space-y-3">
              <label className="block text-xs font-semibold">Peso aprox. (kg):
                <input 
                  type="text" 
                  className="w-full bg-white/10 border border-white/20 rounded p-1 mt-1 text-white text-xs font-bold focus:outline-none focus:bg-white/20" 
                  value={weight} 
                  onChange={e => setWeight(e.target.value)} 
                />
              </label>
              <button 
                onClick={confirm} 
                disabled={confirming} 
                className="w-full bg-white text-green-700 hover:bg-white/90 rounded-lg py-2 font-bold text-xs transition-colors disabled:opacity-50"
              >
                {confirming ? 'Registrando...' : '✅ Ya lo deposité'}
              </button>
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

      {error && error !== 'Iniciando cámara...' && (
        <p className="text-red-600 bg-red-50 rounded-xl p-3 max-w-xl mx-auto text-sm">⚠️ {error}</p>
      )}

      {/* Resultados de Transacción Guardada */}
      {result && (
        <div className="bg-eco-light/20 border border-eco rounded-2xl p-5 text-left max-w-xl mx-auto space-y-2 animate-fade-in">
          <p className="font-bold text-eco text-lg">🎉 ¡Reciclaje registrado con éxito!</p>
          <p className="text-sm">XP ganada: <b>+{result.xp} XP</b> · Nivel actual: <b>{result.level}</b> · 🔥 Racha: <b>{result.streak} días</b></p>
          <p className="text-sm">Mascota: Nivel {result.pet.level} (Energía: {result.pet.energy})</p>
          <p className="text-sm text-gray-600 font-medium">🌍 CO₂ evitado: {result.impact.co2} kg</p>
        </div>
      )}
    </div>
  )
}
