// Index exact public build output bytes, not private workstation evidence.
import { createHash } from 'node:crypto'
import { createReadStream } from 'node:fs'
import { readdir, stat, writeFile } from 'node:fs/promises'
import { fileURLToPath } from 'node:url'
import path from 'node:path'

const dist = fileURLToPath(new URL('../dist/', import.meta.url))
const filename = 'fingerprint-index.json'
const files = []
async function visit(directory) {
  for (const entry of await readdir(directory, { withFileTypes: true })) {
    const full = path.join(directory, entry.name)
    const relative = path.relative(dist, full).split(path.sep).join('/')
    if (relative === filename) continue
    if (entry.isSymbolicLink()) throw new Error('Unexpected symlink in public build: ' + relative)
    if (entry.isDirectory()) await visit(full)
    else if (entry.isFile()) {
      const before = await stat(full)
      const hash = createHash('sha256')
      for await (const chunk of createReadStream(full)) hash.update(chunk)
      const after = await stat(full)
      if (before.size !== after.size || before.mtimeMs !== after.mtimeMs || before.ino !== after.ino) throw new Error('Public file changed while indexing: ' + relative)
      files.push({ path: relative, bytes: after.size, sha256: hash.digest('hex') })
    }
  }
}
await visit(dist)
files.sort((a,b) => a.path.localeCompare(b.path, 'en'))
await writeFile(path.join(dist, filename), JSON.stringify({ schema: 'qnoid-public-fingerprint-index-v1', files }, null, 2) + '\n')
console.log('Public SHA-256 fingerprint index:', files.length, 'files')
