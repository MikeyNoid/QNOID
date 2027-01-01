import assert from 'node:assert/strict'
import { registerHooks } from 'node:module'
import { createHash } from 'node:crypto'
registerHooks({ resolve(specifier, context, nextResolve) {
  return nextResolve(specifier === './verificationEngine' ? './verificationEngine.ts' : specifier, context)
}})
const { verifyPermanodeFingerprint, verifyIndexedFingerprint } = await import('../src/verification/verifyPublicFingerprint.ts')
const encode = x => new TextEncoder().encode(x)
const sha = x => createHash('sha256').update(x).digest('hex')
const report = JSON.stringify({schema:'qnoid-historical-range-verification-v2',checked_blocks:171548,
  sqlite_integrity:'PASS',evidence_integrity:'PASS',errors:[],
  binding:{start_height:107822,end_height:279369},verified_utc:'2027-01-01T02:01:48.519507+00:00'},null,2)+'\n'
const expected = sha(report)
const doc = {schema:'qnoid-permanode-public-status-v2',earlier:{start:107822,end:279369,captured:171548,
  verification:{checked:171548,reportUtc:'2027-01-01T02:01:48.519507+00:00',reportSha256:expected,reportJson:report}}}
const bytes = () => encode(JSON.stringify(doc))
assert.equal((await verifyPermanodeFingerprint(bytes(),expected)).status,'MATCH')
assert.equal((await verifyPermanodeFingerprint(bytes(),sha(bytes()))).status,'MATCH')
doc.earlier.verification.reportJson = report+' '
assert.equal((await verifyPermanodeFingerprint(bytes(),expected)).status,'MISMATCH')
delete doc.earlier.verification.reportJson
assert.equal((await verifyPermanodeFingerprint(bytes(),expected)).status,'UNVERIFIED')
doc.earlier.verification.reportJson = report
doc.earlier.verification.checked = 1
assert.equal((await verifyPermanodeFingerprint(bytes(),expected)).status,'UNVERIFIED')
assert.equal(await verifyPermanodeFingerprint(bytes(),'0'.repeat(64)),null)
doc.earlier.previousVerificationReports=[{...doc.earlier.verification,checked:171548}]
doc.earlier.verification=null
assert.equal((await verifyPermanodeFingerprint(bytes(),expected)).status,'MATCH')

const file=encode('exact public evidence')
const index=encode(JSON.stringify({schema:'qnoid-public-fingerprint-index-v1',files:[{path:'data/a b.json',sha256:sha(file),bytes:file.length}]}))
assert.equal((await verifyIndexedFingerprint(index,sha(file),async path=>{assert.equal(path,'data/a%20b.json');return file})).status,'MATCH')
assert.equal((await verifyIndexedFingerprint(index,sha(file),async()=>encode('tampered'))).status,'MISMATCH')
assert.equal((await verifyIndexedFingerprint(index,sha(file),async()=>{throw Error('unavailable')})).status,'UNVERIFIED')
assert.equal(await verifyIndexedFingerprint(index,'0'.repeat(64),async()=>{throw Error('must not load')}),null)
assert.equal((await verifyIndexedFingerprint(index,sha(index),async()=>{throw Error('must not load')})).status,'MATCH')
console.log('Public fingerprint tests: 12/12 PASS')
