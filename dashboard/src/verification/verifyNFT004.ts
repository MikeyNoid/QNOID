import { verifyBytes, verifyPackage } from './verificationEngine.ts'
import type { FileResult, PackageResult, ExpectedFile } from './verificationEngine.ts'
import index from './nft004-index.json' with { type: 'json' }
import commitment from '../../public/evidence/qsmartselect-f11-nft004/EVIDENCE_COMMITMENT.json' with { type: 'json' }

export const nft004Base = '/evidence/qsmartselect-f11-nft004/'
export const nft004Index = index
export const nft004Inventory = commitment.unique_evidence_inventory
export const nft004Fingerprint = (value: string) =>
  Object.values(index).some(item => item.sha256 === value) ||
  nft004Inventory.some(item => item.sha256 === value)
type RecordEntry = typeof nft004Inventory[number]
const expected = (item: RecordEntry): ExpectedFile => ({
  path: item.canonical.path ?? item.canonical.archive_path + '!' + item.canonical.member,
  bytes: item.bytes, sha256: item.sha256, category: 'nft_committed_payload',
})
const local = (url: string) => url.replace(/^https:\/\/qnoid\.org/, '')
const asPayload = (file: FileResult, item: RecordEntry): FileResult =>
  ({...file, path: expected(item).path, category: 'nft_committed_payload'})

export async function verifyNFT004(read: (url: string) => Promise<Uint8Array>): Promise<PackageResult> {
  const safe = async (url: string) => { try { return await read(url) } catch { return null } }
  const archive = await verifyBytes(await safe(nft004Base + index.commitment.path), index.commitment)
  const files: FileResult[] = []
  const unexpectedFiles: string[] = []
  if (archive.status !== 'MATCH') return { status: archive.status, archive, files, unexpectedFiles, error: 'The minted commitment did not match; inventory verification stopped.' }
  const handled = new Set<string>()
  let completeArchives = true
  for (const published of commitment.published_archive_members) {
    const item = nft004Inventory.find(r => r.canonical.path === published.archive.path)!
    const data = await safe(local(item.canonical.url!))
    const result = await verifyPackage(data, { ...published.archive, verification_members: published.members })
    if (result.status !== 'MATCH') completeArchives = false
    files.push(asPayload(result.archive, item)); handled.add(item.sha256)
    for (const member of result.files) {
      const r = nft004Inventory.find(r => r.canonical.archive_path === published.archive.path && r.canonical.member === member.path)
      if (r) { files.push(asPayload(member, r)); handled.add(r.sha256) }
    }
    unexpectedFiles.push(...result.unexpectedFiles.map(n => published.archive.path + '!' + n))
  }
  for (const r of nft004Inventory.filter(r => !handled.has(r.sha256))) {
    const url = r.canonical.url ? local(r.canonical.url) : nft004Base + r.canonical.path
    files.push(await verifyBytes(await safe(url), expected(r)))
  }
  for (const file of [index.receipt, index.anchor, index.patch]) {
    files.push(await verifyBytes(await safe(nft004Base + file.path), file))
  }
  const payload = files.filter(f => f.category === 'nft_committed_payload')
  const count = new Set(payload.map(f => f.expectedSha256)).size
  const complete = count === commitment.unique_content_count && payload.length === count && completeArchives
  const status = unexpectedFiles.length || files.some(f => f.status === 'MISMATCH') ? 'MISMATCH'
    : complete && files.every(f => f.status === 'MATCH') ? 'MATCH' : 'UNVERIFIED'
  return { status, archive, files, unexpectedFiles, error: complete ? null : 'Incomplete or unavailable canonical evidence inventory.' }
}
