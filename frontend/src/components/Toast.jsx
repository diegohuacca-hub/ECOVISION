import { useEffect } from 'react'

export default function Toast({ toasts, remove }) {
  useEffect(() => {
    if (!toasts.length) return
    const t = setTimeout(() => remove(toasts[0].id), 3500)
    return () => clearTimeout(t)
  }, [toasts])

  return (
    <div className="fixed top-16 right-4 z-50 space-y-2">
      {toasts.map(t => (
        <div key={t.id} className="bg-eco-dark text-white px-5 py-3 rounded-xl shadow-lg animate-pulse">
          {t.text}
        </div>
      ))}
    </div>
  )
}
