import { mkdirSync, copyFileSync } from 'node:fs'

const dist = new URL('../dist/', import.meta.url)
const route = new URL('research/experiment-012-r1-r5/', dist)

mkdirSync(route, { recursive: true })
copyFileSync(
  new URL('index.html', dist),
  new URL('index.html', route)
)

console.log('Permanent Experiment 012 publication entry point created.')