// Run with Node 24+ from the dashboard directory:
// node --experimental-strip-types scripts/verify-comparative-publication.mjs
import { readFileSync } from 'node:fs'
import { createHash } from 'node:crypto'
import assert from 'node:assert/strict'
import { verifyPackage, findPackageForFingerprint } from '../src/verification/verificationEngine.ts'

const root = new URL('../', import.meta.url)
const read = (path) => readFileSync(new URL(path, root))
const catalogue = JSON.parse(read('src/research/components/evidence-packages.json'))
const assessment = JSON.parse(read('src/research/quantumshield/baseline/assessment.json'))
const record = catalogue.find(entry => entry.publication_id === assessment.publication_id)
assert(record)
const sha = bytes => createHash('sha256').update(bytes).digest('hex')
const data = new Uint8Array(read('public' + record.download_url))
const result = await verifyPackage(data, record)
assert.equal(result.status, 'MATCH')
assert.equal(result.files.length, record.archive_members)
assert(result.files.every(file => file.status === 'MATCH'))
assert.equal(result.unexpectedFiles.length, 0)
assert.equal(assessment.files.filter(file => file.category === 'original_research_release').length, 15)
assert.equal(assessment.files.filter(file => file.category === 'original_research_release' && file.filename.endsWith('.zip')).length, 8)
for (const file of assessment.files) {
  const bytes = read('public' + file.download_url)
  assert.equal(bytes.length, file.bytes, file.path)
  assert.equal(sha(bytes), file.sha256, file.path)
}
let resolved = 0
for (const entry of catalogue) {
  const fingerprints = [entry.sha256, entry.manifest_sha256, ...entry.verification_members.map(member => member.sha256)]
  if (entry.nft_commitment_sha256) fingerprints.push(entry.nft_commitment_sha256)
  for (const fingerprint of fingerprints) {
    assert.equal(findPackageForFingerprint(catalogue, fingerprint.toUpperCase(), entry.publication_id)?.publication_id, entry.publication_id)
    resolved++
  }
}
assert.equal(findPackageForFingerprint(catalogue, '0'.repeat(64)), undefined)
assert.equal(findPackageForFingerprint(catalogue, 'invalid'), undefined)
const changed = data.slice()
changed[30] ^= 1
assert.equal((await verifyPackage(changed, record)).status, 'MISMATCH')
console.log('COMPARATIVE PUBLICATION: PASS')
console.log('Actual ZIP members:', result.files.length + '/' + record.archive_members, 'MATCH')
console.log('Individual downloads:', assessment.files.length + '/' + assessment.files.length, 'MATCH')
console.log('Registered fingerprint resolution checks:', resolved)
console.log('Altered package rejected; invalid and unknown fingerprints rejected.')
