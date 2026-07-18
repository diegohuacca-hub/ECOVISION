import { useState } from 'react'
import api from '../api/client'

export default function Chat() {
  const [messages, setMessages] = useState([
    { role: 'bot', text: '¡Hola! Soy el agente EcoVision 🌱 ¿Qué deseas saber sobre reciclaje?' }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)

  const send = async (e) => {
    e.preventDefault()
    if (!input.trim()) return
    const text = input
    setMessages(m => [...m, { role: 'user', text }])
    setInput('')
    setLoading(true)
    try {
      const { data } = await api.post('/chat', { message: text })
      setMessages(m => [...m, { role: 'bot', text: data.data.response }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="max-w-xl mx-auto p-6 flex flex-col h-[calc(100vh-60px)]">
      <h1 className="text-2xl font-bold text-eco mb-4">🤖 Agente EcoVision</h1>
      <div className="flex-1 overflow-y-auto space-y-3 pb-4">
        {messages.map((m, i) => (
          <div key={i} className={`max-w-[80%] p-3 rounded-2xl ${m.role === 'user' ? 'bg-eco text-white ml-auto' : 'bg-white shadow'}`}>
            {m.text}
          </div>
        ))}
        {loading && <div className="bg-white shadow p-3 rounded-2xl w-20">…</div>}
      </div>
      <form onSubmit={send} className="flex gap-2">
        <input className="flex-1 border rounded-lg p-3" placeholder="¿Dónde boto una caja de pizza?" value={input} onChange={e => setInput(e.target.value)} />
        <button className="bg-eco text-white rounded-lg px-5 font-semibold">Enviar</button>
      </form>
    </div>
  )
}
