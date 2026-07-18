import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../api/client'

const STEPS = [
  { icon: '🌱', title: '¡Bienvenido a EcoVision!', body: 'Aquí el reciclaje se convierte en un juego. Recicla, gana puntos, cuida tu mascota y compite con tus compañeros de TECSUP.' },
  { icon: '♻️', title: '¿Cómo reciclar?', body: 'Cada material va en su contenedor:', items: ['🍾 Botella PET → amarillo', '📄 Papel → azul', '📦 Cartón → azul', '🥫 Lata → rojo', '🫙 Vidrio → verde'] },
  { icon: '🤖', title: '¿Cómo funciona la IA?', body: 'Acerca el residuo a la cámara y nuestra inteligencia artificial lo identificará al instante, indicándote exactamente dónde depositarlo.' },
  { icon: '⚡', title: '¿Cómo ganar puntos?', body: 'Cada reciclaje suma XP. Completa retos (+100 XP), mantén tu racha diaria y desbloquea insignias para subir de nivel.' },
  { icon: '🐢', title: 'Conoce a tu mascota', body: 'Tu mascota Eco crece contigo: si reciclas está feliz y evoluciona; si la abandonas, se pone triste. ¡No la dejes sola!' },
  { icon: '🎯', title: 'Tu primer reto', body: 'Ya tienes activo el reto "Semana PET": recicla 5 botellas y gana 100 XP. ¡Empecemos!' },
]

export default function Tutorial() {
  const [step, setStep] = useState(0)
  const nav = useNavigate()
  const s = STEPS[step]
  const last = step === STEPS.length - 1

  const finish = async () => {
    await api.post('/users/tutorial-done')
    nav('/facial')
  }

  return (
    <div className="flex items-center justify-center min-h-[calc(100vh-60px)] p-4">
      <div className="bg-white rounded-3xl shadow-xl p-8 max-w-md w-full text-center space-y-4">
        <div className="text-6xl">{s.icon}</div>
        <h1 className="text-2xl font-bold text-eco">{s.title}</h1>
        <p className="text-gray-600">{s.body}</p>
        {s.items && <div className="text-left bg-gray-50 rounded-xl p-4 space-y-1">{s.items.map(i => <p key={i}>{i}</p>)}</div>}
        <div className="flex justify-center gap-2">
          {STEPS.map((_, i) => <div key={i} className={`h-2 w-2 rounded-full ${i === step ? 'bg-eco' : 'bg-gray-300'}`} />)}
        </div>
        <div className="flex gap-3">
          {step > 0 && <button onClick={() => setStep(step - 1)} className="flex-1 border border-eco text-eco rounded-lg py-2">Atrás</button>}
          <button onClick={last ? finish : () => setStep(step + 1)} className="flex-1 bg-eco text-white rounded-lg py-2 font-semibold">
            {last ? '¡Comenzar! 🚀' : 'Siguiente'}
          </button>
        </div>
        {!last && <button onClick={finish} className="text-sm text-gray-400">Saltar tutorial</button>}
      </div>
    </div>
  )
}
