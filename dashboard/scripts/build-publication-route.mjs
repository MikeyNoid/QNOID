import { mkdirSync, copyFileSync } from 'node:fs'

const dist = new URL('../dist/', import.meta.url)
const route = new URL('research/experiment-012-r1-r5/', dist)

mkdirSync(route, { recursive: true })
copyFileSync(
  new URL('index.html', dist),
  new URL('index.html', route)
)

console.log('Permanent Experiment 012 publication entry point created.')

const f11Route = new URL('research/quantumshield/f11/', dist)

mkdirSync(f11Route, { recursive: true })
copyFileSync(
  new URL('index.html', dist),
  new URL('index.html', f11Route)
)

console.log('Permanent QuantumShield F11 publication entry point created.')

const permanodeRoute = new URL('permanode/', dist)
mkdirSync(permanodeRoute, { recursive: true })
copyFileSync(new URL('index.html', dist), new URL('index.html', permanodeRoute))
console.log('Permanent QNOID Permanode entry point created.')

const comparativeRoute = new URL('research/quantumshield/comparative/', dist)
mkdirSync(comparativeRoute, { recursive: true })
copyFileSync(new URL('index.html', dist), new URL('index.html', comparativeRoute))
console.log('Permanent QuantumShield comparative publication entry point created.')

const qsmartselectRoute = new URL('research/qsmartselect/f11-comparative/', dist)
mkdirSync(qsmartselectRoute, { recursive: true })
copyFileSync(new URL('index.html', dist), new URL('index.html', qsmartselectRoute))
console.log('Permanent QSmartSelect comparative hardware publication entry point created.')

const qsmartselectLatestRoute = new URL('research/qsmartselect/v2.1.0/', dist)
mkdirSync(qsmartselectLatestRoute, { recursive: true })
copyFileSync(new URL('index.html', dist), new URL('index.html', qsmartselectLatestRoute))
console.log('Permanent QSmartSelect v2.1.0 research checkpoint entry point created.')

for (const path of ['research/', 'parano1d/', 'parano1d/trace/', 'parano1d/requests/', 'research/parano1d/ownership-proofs/']) {
  const directory = new URL(path, dist)
  mkdirSync(directory, { recursive: true })
  copyFileSync(new URL('index.html', dist), new URL('index.html', directory))
  console.log('Permanent dashboard route created: ' + path)
}
