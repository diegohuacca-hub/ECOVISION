// Mascota SVG que cambia según estado, nivel y accesorios equipados
const MOOD = {
  FELIZ:        { body: '#66BB6A', eye: 'M-6,-2 a2.5,2.5 0 1,0 5,0', mouth: 'M -8 8 Q 0 16 8 8', extra: null },
  EVOLUCIONADA: { body: '#26C6DA', eye: 'M-6,-2 a2.5,2.5 0 1,0 5,0', mouth: 'M -8 8 Q 0 16 8 8', extra: '✨' },
  HAMBRIENTA:   { body: '#FFB74D', eye: 'M-6,-2 a2.5,2.5 0 1,0 5,0', mouth: 'M -6 10 a 6 6 0 0 0 12 0 z', extra: '🍃' },
  TRISTE:       { body: '#90A4AE', eye: 'M-6,-2 a2.5,2.5 0 1,0 5,0', mouth: 'M -8 14 Q 0 6 8 14', extra: '💧' },
  ENFERMA:      { body: '#A1887F', eye: 'M -8 -4 l 5 5 M -3 -4 l -5 5', mouth: 'M -8 12 Q 0 8 8 12', extra: '🤒' },
  DORMIDA:      { body: '#9575CD', eye: 'M -8 -2 h 5', mouth: 'M -5 10 h 10', extra: '💤' },
}

export default function EcoPet({ state = 'FELIZ', level = 1, accessories = [] }) {
  const m = MOOD[state] || MOOD.FELIZ
  const size = Math.min(1 + level * 0.06, 1.6) // crece con el nivel
  const icons = accessories.map(a => a.icono)

  return (
    <div className="relative inline-block">
      <svg viewBox="-60 -70 120 140" className="w-44 h-52 mx-auto">
        <g transform={`scale(${size})`}>
          {/* caparazón */}
          <ellipse cx="0" cy="18" rx="34" ry="26" fill={m.body} stroke="#33691E" strokeWidth="2.5" />
          <path d="M -20 6 Q 0 -6 20 6 M -26 18 H 26 M -20 30 Q 0 42 20 30" stroke="#33691E" strokeWidth="2" fill="none" opacity="0.5" />
          {/* patas */}
          <ellipse cx="-26" cy="38" rx="8" ry="6" fill={m.body} stroke="#33691E" strokeWidth="2" />
          <ellipse cx="26" cy="38" rx="8" ry="6" fill={m.body} stroke="#33691E" strokeWidth="2" />
          {/* cabeza */}
          <circle cx="0" cy="-24" r="20" fill={m.body} stroke="#33691E" strokeWidth="2.5" />
          <g transform="translate(0,-26)">
            <path d={m.eye} stroke="#1B5E20" strokeWidth="2.5" fill="#1B5E20" transform="translate(-4,0)" />
            <path d={m.eye} stroke="#1B5E20" strokeWidth="2.5" fill="#1B5E20" transform="translate(10,0)" />
            <path d={m.mouth} stroke="#1B5E20" strokeWidth="2.5" fill={state === 'HAMBRIENTA' ? '#1B5E20' : 'none'} />
          </g>
          {/* hojita de nivel alto */}
          {level >= 5 && <text x="14" y="-40" fontSize="14">🌿</text>}
        </g>
      </svg>
      {/* accesorios como capas emoji */}
      {icons.includes('🎩') && <span className="absolute top-0 left-1/2 -translate-x-1/2 text-3xl">🎩</span>}
      {icons.includes('🕶️') && <span className="absolute top-12 left-1/2 -translate-x-1/2 text-2xl">🕶️</span>}
      {icons.includes('🎒') && <span className="absolute bottom-10 right-4 text-3xl">🎒</span>}
      {icons.includes('🪽') && <span className="absolute bottom-14 left-2 text-3xl">🪽</span>}
      {icons.includes('🏅') && <span className="absolute bottom-6 left-1/2 -translate-x-1/2 text-2xl">🏅</span>}
      {m.extra && <span className="absolute top-2 right-4 text-2xl animate-bounce">{m.extra}</span>}
    </div>
  )
}
