import { verifyBytes, verifyPackage } from './verificationEngine.ts'
import type { FileResult, PackageResult, ExpectedFile } from './verificationEngine.ts'
import index from './nft003-index.json' with { type: 'json' }
import commitment from '../../public/evidence/quantumshield-comparative-nft003/EVIDENCE_COMMITMENT.json' with { type: 'json' }

export const nft003Base = '/evidence/quantumshield-comparative-nft003/'
export const nft003Index = index
type RecordEntry = typeof commitment.unique_evidence_inventory[number]
export const nft003Inventory = commitment.unique_evidence_inventory
export const nft003Fingerprint = (value: string) =>
  Object.values(index).some(item => item.sha256 === value) ||
  nft003Inventory.some(item => item.sha256 === value)

const expected = (item: RecordEntry): ExpectedFile => ({
  path: item.canonical.path ?? item.canonical.archive_path + '!' + item.canonical.member,
  bytes: item.bytes, sha256: item.sha256, category: 'nft_committed_payload',
})
const local = (url: string) => url.replace(/^https:\/\/qnoid\.org/, '')
const asPayload = (file: FileResult, item: RecordEntry): FileResult =>
  ({ ...file, path: expected(item).path, category: 'nft_committed_payload' })

export async function verifyNFT003(read: (url: string) => Promise<Uint8Array>): Promise<PackageResult> {
  const safe = async (url: string) => { try { return await read(url) } catch { return null } }
  const bytes = await safe(nft003Base + index.commitment.path)
  const archive = await verifyBytes(bytes, index.commitment)
  const files: FileResult[] = []
  if (archive.status !== 'MATCH') return { status: archive.status, archive, files, unexpectedFiles: [], error: 'The minted commitment did not match; inventory verification stopped.' }
  const records = nft003Inventory
  // The imported inventory is the very same immutable public JSON whose bytes
  // were just checked against the on-chain commitment fingerprint.
  const handled = new Set<string>()
  const unexpectedFiles: string[] = []
  for (const published of commitment.published_archive_members) {
    const item = records.find(r => r.canonical.path === published.archive.path)!
    const data = await safe(local(item.canonical.url!))
    const result = await verifyPackage(data, { ...published.archive, verification_members: published.members })
    files.push(asPayload(result.archive, item)); handled.add(item.sha256)
    for (const member of result.files) {
      const r = records.find(r => r.canonical.archive_path === published.archive.path && r.canonical.member === member.path)
      if (r) { files.push(asPayload(member, r)); handled.add(r.sha256) }
    }
    unexpectedFiles.push(...result.unexpectedFiles.map(n => published.archive.path + '!' + n))
  }
  const supplement = records.filter(r => ['new_supplement','new_artwork_config'].includes(r.canonical.publication))
  const result = await verifyPackage(await safe(nft003Base + index.supplement.path), { ...index.supplement, verification_members: supplement.map(expected) })
  files.push({...result.archive, path: index.supplement.path})
  unexpectedFiles.push(...result.unexpectedFiles)
  for (const member of result.files) { files.push(member); handled.add(member.expectedSha256) }
  const direct = records.filter(r => !handled.has(r.sha256))
  for (let i = 0; i < direct.length; i += 6) {
    files.push(...await Promise.all(direct.slice(i, i+6).map(async r => {
      const url = r.canonical.url ? local(r.canonical.url) : nft003Base + r.canonical.path
      return verifyBytes(await safe(url), expected(r))
    })))
  }
  for (const file of [index.receipt, index.anchor]) files.push(await verifyBytes(await safe(nft003Base + file.path), file))
  const count = files.filter(f => f.category === 'nft_committed_payload').length
  const status = unexpectedFiles.length || files.some(f => f.status === 'MISMATCH') ? 'MISMATCH'
    : count === 83 && files.every(f => f.status === 'MATCH') ? 'MATCH' : 'UNVERIFIED'
  return { status, archive, files, unexpectedFiles, error: count !== 83 ? 'Incomplete canonical evidence inventory.' : null }
}
