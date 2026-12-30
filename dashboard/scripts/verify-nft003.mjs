import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import assert from 'node:assert/strict'
import { verifyNFT003, nft003Fingerprint, nft003Inventory, nft003Index } from '../src/verification/verifyNFT003.ts'
const frozenSource = process.argv[2]
const read = async url => {
  if (url.startsWith('https://raw.githubusercontent.com/')) {
    if (frozenSource) {
      const pathname = url.split('/37f91b5fb842195b698facfa6d3586ba254c27e2/')[1]
      return new Uint8Array(readFileSync(resolve(frozenSource,'evidence/stage1_sources',pathname)))
    }
    const response = await fetch(url)
    if (!response.ok) throw Error('Source unavailable: '+url)
    return new Uint8Array(await response.arrayBuffer())
  }
  return new Uint8Array(readFileSync(resolve('public',url.slice(1))))
}
const result = await verifyNFT003(read)
console.log('Status:', result.status)
console.log('Unique committed records:', result.files.filter(f=>f.category==='nft_committed_payload' && f.status==='MATCH').length)
for (const file of result.files.filter(f=>f.status!=='MATCH')) console.log(file.path,file.status,file.message)
assert.equal(result.status,'MATCH')
assert.equal(result.files.filter(f=>f.category==='nft_committed_payload').length,83)
assert.equal(new Set(nft003Inventory.map(f=>f.sha256)).size,83)
for(const file of [...nft003Inventory,...Object.values(nft003Index)]) assert(nft003Fingerprint(file.sha256))
const mutated = await verifyNFT003(async url => { const b=await read(url); if(url.endsWith('NFT003_SUPPLEMENTAL_EVIDENCE.zip')) b[35]^=1; return b })
assert.equal(mutated.status,'MISMATCH')
const unavailable = await verifyNFT003(async url => { if(url.startsWith('https://')) throw Error('Offline');return read(url) })
assert.equal(unavailable.status,'UNVERIFIED')
const wrongCommitment = await verifyNFT003(async url => { const b=await read(url); if(url.endsWith('EVIDENCE_COMMITMENT.json')) b[0]^=1; return b })
assert.equal(wrongCommitment.status,'MISMATCH')
console.log('NFT003 VERIFICATION: PASS — all 83 evidence digests, receipt, record, commitment and supplemental ZIP; tampering and unavailable sources rejected.')
