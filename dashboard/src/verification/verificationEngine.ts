export type VerificationStatus =
  'MATCH' | 'MISMATCH' | 'UNVERIFIED'

export type ExpectedFile = {
  path: string
  bytes: number
  sha256: string
  category?: string
}

export type ExpectedPackage = {
  bytes: number
  sha256: string
  verification_members: ExpectedFile[]
}

// A copied package, manifest, NFT commitment or individual member fingerprint
// resolves to its containing evidence package. Verify actual bytes, not just
// catalogue presence. Prefer the selected package if a hash is shared.
export function findPackageForFingerprint<T extends ExpectedPackage & {
  publication_id: string
  manifest_sha256: string
  nft_commitment_sha256: string | null
}>(packages: T[], fingerprint: string, preferredId?: string): T | undefined {
  const value = fingerprint.trim().toLowerCase()
  if (!/^[a-f0-9]{64}$/.test(value)) return undefined
  const matches = (item: T) =>
    item.sha256 === value ||
    item.manifest_sha256 === value ||
    item.nft_commitment_sha256 === value ||
    item.verification_members.some(member => member.sha256 === value)
  return packages.find(item => item.publication_id === preferredId && matches(item)) ??
    packages.find(matches)
}

export type FileResult = {
  path: string
  category?: string
  status: VerificationStatus
  expectedSha256: string
  actualSha256: string | null
  expectedBytes: number
  actualBytes: number | null
  message: string
}

export type PackageResult = {
  status: VerificationStatus
  archive: FileResult
  files: FileResult[]
  unexpectedFiles: string[]
  error: string | null
}

const MAX_ARCHIVE = 16 * 1024 * 1024
const MAX_MEMBER = 8 * 1024 * 1024
const MAX_TOTAL = 64 * 1024 * 1024
const MAX_ENTRIES = 1000

function requireCheck(condition: boolean, message: string) {
  if (!condition) {
    throw new Error(message)
  }
}

export async function sha256(data: Uint8Array): Promise<string> {
  const result = await crypto.subtle.digest(
    'SHA-256',
    Uint8Array.from(data).buffer as ArrayBuffer
  )

  return Array.from(new Uint8Array(result))
    .map(value => value.toString(16).padStart(2, '0'))
    .join('')
}

function unverified(
  expected: ExpectedFile,
  message: string
): FileResult {
  return {
    path: expected.path,
    category: expected.category,
    status: 'UNVERIFIED',
    expectedSha256: expected.sha256,
    actualSha256: null,
    expectedBytes: expected.bytes,
    actualBytes: null,
    message,
  }
}

export async function verifyBytes(
  data: Uint8Array | null,
  expected: ExpectedFile
): Promise<FileResult> {
  if (data === null) {
    return unverified(expected, 'Evidence file unavailable.')
  }

  try {
    const actualSha256 = await sha256(data)

    const match =
      data.length === expected.bytes &&
      actualSha256 === expected.sha256

    return {
      path: expected.path,
      category: expected.category,
      status: match ? 'MATCH' : 'MISMATCH',
      expectedSha256: expected.sha256,
      actualSha256,
      expectedBytes: expected.bytes,
      actualBytes: data.length,
      message: match
        ? 'Matches the trusted fingerprint.'
        : 'Bytes differ from the trusted evidence.',
    }
  } catch {
    return unverified(
      expected,
      'SHA-256 calculation unavailable.'
    )
  }
}

type ZipEntry = {
  name: string
  method: number
  expandedSize: number
  compressed: Uint8Array
}

function inspectZip(data: Uint8Array): Map<string, ZipEntry> {
  requireCheck(
    data.length >= 22 && data.length <= MAX_ARCHIVE,
    'Unsupported archive size.'
  )

  const view = new DataView(
    data.buffer,
    data.byteOffset,
    data.byteLength
  )

  const end = data.length - 22

  requireCheck(
    view.getUint32(end, true) === 0x06054b50,
    'Invalid or unsupported ZIP end record.'
  )

  requireCheck(
    view.getUint16(end + 4, true) === 0 &&
    view.getUint16(end + 6, true) === 0 &&
    view.getUint16(end + 20, true) === 0,
    'Split archives and ZIP comments are not supported.'
  )

  const count = view.getUint16(end + 10, true)
  const directorySize = view.getUint32(end + 12, true)
  const directoryOffset = view.getUint32(end + 16, true)

  requireCheck(
    count > 0 &&
    count <= MAX_ENTRIES &&
    view.getUint16(end + 8, true) === count,
    'Invalid ZIP entry count.'
  )

  requireCheck(
    directoryOffset + directorySize === end,
    'Invalid central directory.'
  )

  const decoder = new TextDecoder('utf-8', { fatal: true })

  const entries = new Map<string, ZipEntry>()

  const ranges: Array<[number, number]> = []

  let position = directoryOffset
  let total = 0

  for (let index = 0; index < count; index++) {
    requireCheck(
      position + 46 <= end &&
      view.getUint32(position, true) === 0x02014b50,
      'Invalid central directory entry.'
    )

    const flags = view.getUint16(position + 8, true)
    const method = view.getUint16(position + 10, true)
    const crc = view.getUint32(position + 16, true)
    const packed = view.getUint32(position + 20, true)
    const expanded = view.getUint32(position + 24, true)

    const nameLength = view.getUint16(position + 28, true)
    const extraLength = view.getUint16(position + 30, true)
    const commentLength = view.getUint16(position + 32, true)

    const local = view.getUint32(position + 42, true)

    const next =
      position + 46 + nameLength + extraLength + commentLength

    requireCheck(
      next <= end &&
      view.getUint16(position + 34, true) === 0 &&
      (flags & ~0x0800) === 0 &&
      (method === 0 || method === 8),
      'Unsupported ZIP member format.'
    )

    const name = decoder.decode(
      data.subarray(position + 46, position + 46 + nameLength)
    )

    requireCheck(
      /^[A-Za-z0-9_.\/-]+$/.test(name) &&
      !name.startsWith('/') &&
      !name.endsWith('/') &&
      name.split('/').every(part =>
        part !== '' && part !== '.' && part !== '..'
      ) &&
      !entries.has(name),
      'Invalid or duplicate ZIP member path.'
    )

    total += expanded

    requireCheck(
      expanded <= MAX_MEMBER && total <= MAX_TOTAL,
      'ZIP expansion limit exceeded.'
    )

    requireCheck(
      local + 30 <= directoryOffset &&
      view.getUint32(local, true) === 0x04034b50,
      'Invalid local ZIP header.'
    )

    const localNameLength = view.getUint16(local + 26, true)
    const localExtraLength = view.getUint16(local + 28, true)

    const start = local + 30 + localNameLength + localExtraLength
    const finish = start + packed

    requireCheck(
      finish <= directoryOffset &&
      view.getUint16(local + 6, true) === flags &&
      view.getUint16(local + 8, true) === method &&
      view.getUint32(local + 14, true) === crc &&
      view.getUint32(local + 18, true) === packed &&
      view.getUint32(local + 22, true) === expanded &&
      decoder.decode(
        data.subarray(local + 30, local + 30 + localNameLength)
      ) === name,
      'Inconsistent ZIP member headers.'
    )

    ranges.push([local, finish])

    entries.set(name, {
      name,
      method,
      expandedSize: expanded,
      compressed: data.subarray(start, finish),
    })

    position = next
  }

  requireCheck(position === end, 'Unexpected directory contents.')

  ranges.sort((a, b) => a[0] - b[0])

  for (let index = 1; index < ranges.length; index++) {
    requireCheck(
      ranges[index][0] >= ranges[index - 1][1],
      'Overlapping ZIP members.'
    )
  }

  return entries
}

async function expand(entry: ZipEntry): Promise<Uint8Array> {
  if (entry.method === 0) {
    requireCheck(
      entry.compressed.length === entry.expandedSize,
      'Invalid stored ZIP member size.'
    )
    return entry.compressed
  }

  const input = new Blob([
    Uint8Array.from(entry.compressed).buffer as ArrayBuffer
  ])

  const reader = input
    .stream()
    .pipeThrough(new DecompressionStream('deflate-raw'))
    .getReader()

  const result = new Uint8Array(entry.expandedSize)

  let offset = 0

  try {
    while (true) {
      const next = await reader.read()

      if (next.done) {
        break
      }

      requireCheck(
        offset + next.value.length <= result.length,
        'ZIP decompression exceeded declared size.'
      )

      result.set(next.value, offset)
      offset += next.value.length
    }

    requireCheck(
      offset === result.length,
      'ZIP member size mismatch.'
    )

    return result
  } catch (error) {
    await reader.cancel().catch(() => {})
    throw error
  } finally {
    reader.releaseLock()
  }
}

export async function verifyPackage(
  data: Uint8Array | null,
  expected: ExpectedPackage
): Promise<PackageResult> {
  const archiveExpected: ExpectedFile = {
    path: 'Complete ZIP package',
    bytes: expected.bytes,
    sha256: expected.sha256,
  }

  const archive =
    data !== null && data.length > MAX_ARCHIVE
      ? unverified(archiveExpected, 'Archive exceeds size limit.')
      : await verifyBytes(data, archiveExpected)

  const result: PackageResult = {
    status: 'UNVERIFIED',
    archive,
    files: expected.verification_members.map(
      item => unverified(item, 'File not examined.')
    ),
    unexpectedFiles: [],
    error: null,
  }

  if (data === null || data.length > MAX_ARCHIVE) {
    return result
  }

  try {
    const entries = inspectZip(data)

    const expectedPaths = new Set(
      expected.verification_members.map(item => item.path)
    )

    result.unexpectedFiles = Array.from(entries.keys())
      .filter(name => !expectedPaths.has(name))

    result.files = []

    for (const item of expected.verification_members) {
      const entry = entries.get(item.path)

      if (!entry) {
        result.files.push(
          unverified(item, 'Expected file missing from ZIP.')
        )
        continue
      }

      try {
        const bytes = await expand(entry)
        result.files.push(await verifyBytes(bytes, item))
      } catch {
        result.files.push(
          unverified(item, 'ZIP member could not be decoded.')
        )
      }
    }
  } catch (error) {
    result.error = error instanceof Error
      ? error.message
      : 'Archive could not be inspected.'
  }

  if (
    archive.status === 'MISMATCH' ||
    result.unexpectedFiles.length > 0 ||
    result.files.some(file => file.status === 'MISMATCH')
  ) {
    result.status = 'MISMATCH'
  } else if (
    archive.status === 'MATCH' &&
    !result.error &&
    result.files.every(file => file.status === 'MATCH')
  ) {
    result.status = 'MATCH'
  }

  return result
}
