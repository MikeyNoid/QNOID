import { sha256 } from './verificationEngine'

export type DirectFingerprintResult = {
  title: string
  expected: string
  actual: string | null
  status: 'MATCH' | 'MISMATCH' | 'UNVERIFIED'
  detail: string
  reportJson?: string
}

type JsonObject = Record<string, unknown>
const asObject = (value: unknown): JsonObject | null =>
  value !== null && typeof value === 'object' && !Array.isArray(value) ? value as JsonObject : null

function parse(data: Uint8Array): JsonObject {
  const decoded: unknown = JSON.parse(new TextDecoder('utf-8', { fatal: true }).decode(data))
  const value = asObject(decoded)
  if (!value) throw new Error('Invalid public evidence document')
  return value
}

export async function verifyPermanodeFingerprint(data: Uint8Array, expected: string): Promise<DirectFingerprintResult | null> {
  const doc = parse(data)
  if (doc.schema !== 'qnoid-permanode-public-status-v2') throw new Error('Unexpected Permanode status schema')
  const direct = await sha256(data)
  if (direct === expected) return {
    title: 'Permanode public snapshot', expected, actual: direct, status: 'MATCH',
    detail: 'The published status JSON exactly matches the supplied SHA-256. This does not independently verify the underlying blockchain data.',
  }
  for (const [key, title, start, end] of [
    ['earlier', 'Permanode — earlier history', 107822, 279369],
    ['original', 'Permanode — original historical archive', 279370, 436128],
  ] as const) {
    const range = asObject(doc[key])
    const current = asObject(range?.verification)
    const past = Array.isArray(range?.previousVerificationReports)
      ? range.previousVerificationReports.map(asObject).find(row => row?.reportSha256 === expected)
      : null
    const isCurrent = current?.reportSha256 === expected
    const verification = isCurrent ? current : past
    if (!range || !verification || verification.reportSha256 !== expected) continue
    const result: DirectFingerprintResult = {
      title: title + (isCurrent ? '' : ' (previous report)'), expected, actual: null, status: 'UNVERIFIED',
      detail: 'The report bytes are not available for verification. A recorded fingerprint alone is not proof of integrity.',
    }
    const raw = verification.reportJson
    if (typeof raw !== 'string' || raw.length > 16384) return result
    const actual = await sha256(new TextEncoder().encode(raw))
    result.actual = actual
    if (actual !== expected) return { ...result, status: 'MISMATCH', detail: 'The published report bytes do not match the supplied fingerprint.' }
    try {
      const report = asObject(JSON.parse(raw))
      const binding = asObject(report?.binding)
      if (!report || !binding ||
          report.schema !== 'qnoid-historical-range-verification-v2' ||
          binding.start_height !== start || binding.end_height !== end ||
          range.start !== start || range.end !== end ||
          typeof report.checked_blocks !== 'number' ||
          report.checked_blocks !== verification.checked || (isCurrent && report.checked_blocks !== range.captured) ||
          report.verified_utc !== verification.reportUtc ||
          report.sqlite_integrity !== 'PASS' || report.evidence_integrity !== 'PASS' ||
          !Array.isArray(report.errors) || report.errors.length !== 0) {
        return { ...result, status: 'UNVERIFIED', detail: 'The fingerprint matches, but report metadata or integrity results could not be validated.' }
      }
      return { ...result, status: 'MATCH', reportJson: raw,
        detail: 'The exact verification report matches. It records ' + report.checked_blocks.toLocaleString('en-GB') + ' checked block records and a PASS for SQLite and preserved evidence integrity. This verifies the report file, not an independent scan of the source databases.' }
    } catch {
      return { ...result, detail: 'The fingerprint matches, but the report could not be interpreted.' }
    }
  }
  return null
}

export async function verifyIndexedFingerprint(
  indexBytes: Uint8Array, expected: string,
  load: (path: string, expectedBytes: number) => Promise<Uint8Array>,
): Promise<DirectFingerprintResult | null> {
  const index = parse(indexBytes)
  if (index.schema !== 'qnoid-public-fingerprint-index-v1' || !Array.isArray(index.files)) throw new Error('Invalid public fingerprint index')
  if (await sha256(indexBytes) === expected) return {
    title: 'Public fingerprint index', expected, actual: expected, status: 'MATCH',
    detail: 'The exact published index matches the supplied fingerprint.',
  }
  for (const entry of index.files) {
    const row = asObject(entry)
    if (!row || row.sha256 !== expected) continue
    const title = typeof row.path === 'string' ? row.path : 'Public evidence file'
    const result: DirectFingerprintResult = { title, expected, actual: null, status: 'UNVERIFIED', detail: 'The public file could not be retrieved.' }
    if (typeof row.path !== 'string' || !row.path || row.path.split('/').some(part => !part || part === '.' || part === '..' || part.includes('\\') || /[\u0000-\u001f]/.test(part)) ||
        typeof row.bytes !== 'number' || !Number.isSafeInteger(row.bytes) || row.bytes < 0) return result
    try {
      const bytes = await load(row.path.split('/').map(encodeURIComponent).join('/'), row.bytes)
      const actual = await sha256(bytes)
      return { ...result, actual,
        status: actual === expected && bytes.length === row.bytes ? 'MATCH' : 'MISMATCH',
        detail: actual === expected && bytes.length === row.bytes
          ? 'The published file was independently hashed and matches the supplied SHA-256.'
          : 'The retrieved bytes do not match the expected fingerprint or size.' }
    } catch {
      return result
    }
  }
  return null
}
