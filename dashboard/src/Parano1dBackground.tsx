import type { CSSProperties } from 'react'
import logo from './parano1d-logo.webp'

const particles = [
  [78, 8, 260, 0.16, 42, -8, 60, -45],
  [12, 24, 72, 0.22, 28, -12, -35, 75],
  [43, 18, 95, 0.18, 35, -20, 90, 45],
  [89, 35, 64, 0.25, 31, -7, -65, 80],
  [25, 43, 115, 0.24, 38, -17, 85, -60],
  [62, 40, 85, 0.22, 29, -11, -70, 65],
  [8, 62, 125, 0.20, 44, -24, 70, -80],
  [48, 64, 60, 0.26, 26, -6, -90, 55],
  [82, 68, 100, 0.22, 37, -19, -50, -75],
  [30, 83, 75, 0.24, 32, -14, 65, -85],
  [65, 90, 140, 0.18, 46, -22, -80, -60],
  [94, 88, 48, 0.26, 25, -9, -55, -90],
]

export default function Parano1dBackground() {
  return (
    <div className="parano1d-background" aria-hidden="true">
      {particles.map((p, index) => (
        <img
          key={index}
          src={logo}
          alt=""
          draggable={false}
          className="parano1d-particle"
          style={{
            '--particle-x': `${p[0]}%`,
            '--particle-y': `${p[1]}%`,
            '--particle-size': `${p[2]}px`,
            '--particle-opacity': p[3],
            '--particle-duration': `${p[4]}s`,
            '--particle-delay': `${p[5]}s`,
            '--particle-drift-x': `${p[6]}px`,
            '--particle-drift-y': `${p[7]}px`,
          } as CSSProperties}
        />
      ))}
    </div>
  )
}