import CopyableFingerprint from '../research/components/CopyableFingerprint'
import { useEffect, useRef, useState } from 'react'
import type { FormEvent } from 'react'

import { verifyNFT003, nft003Fingerprint, nft003Index } from './verifyNFT003'
import { verifyNFT004, nft004Fingerprint, nft004Index } from './verifyNFT004'
import packages from '../research/components/evidence-packages.json'


import {
  verifyPackage,
  findPackageForFingerprint,
  sha256,
} from './verificationEngine'

import type {
  FileResult,
  PackageResult,
  VerificationStatus,
} from './verificationEngine'

import { verifyPermanodeFingerprint, verifyIndexedFingerprint } from './verifyPublicFingerprint'
import type { DirectFingerprintResult } from './verifyPublicFingerprint'

import '../research/experiment012/Experiment012Evidence.css'
import './EvidenceVerifier.css'

const MAX_ARCHIVE = 16 * 1024 * 1024

async function readPublicPackage(
  url: string,
  signal: AbortSignal,
  maxBytes = MAX_ARCHIVE
): Promise<Uint8Array> {
  const response = await fetch(url, {
    signal,
    cache: 'no-store',
    credentials: 'omit',
    redirect: 'error',
  })

  if (!response.ok || !response.body) {
    throw new Error('Public evidence unavailable.')
  }

  const length = Number(response.headers.get('Content-Length'))

  if (Number.isFinite(length) && length > maxBytes) {
    throw new Error('Package exceeds the verification size limit.')
  }

  const reader = response.body.getReader()

  const chunks: Uint8Array[] = []

  let total = 0

  try {
    while (true) {
      const next = await reader.read()

      if (next.done) {
        break
      }

      total += next.value.length

      if (total > maxBytes) {
        throw new Error('Package exceeds the verification size limit.')
      }

      chunks.push(next.value)
    }
  } catch (error) {
    await reader.cancel().catch(() => {})
    throw error
  } finally {
    reader.releaseLock()
  }

  const data = new Uint8Array(total)

  let offset = 0

  for (const chunk of chunks) {
    data.set(chunk, offset)
    offset += chunk.length
  }

  return data
}

function Status({ status }: { status: VerificationStatus }) {
  return (
    <span className="qnoid-verify-status" data-status={status}>
      {status}
    </span>
  )
}

function FileDetails({ result }: { result: FileResult }) {
  return (
    <details className="experiment-evidence-details qnoid-verify-file">
      <summary>
        <span>{result.path}</span>
        <Status status={result.status} />
      </summary>

      <div className="qnoid-verify-file-info">
        <p>{result.message}</p>

        <span>Expected SHA-256</span>
        <CopyableFingerprint value={result.expectedSha256} />

        <span>Calculated SHA-256</span>
        {result.actualSha256
          ? <CopyableFingerprint value={result.actualSha256} />
          : <span>Not calculated</span>}

        <p>
          Expected bytes: {result.expectedBytes.toLocaleString('en-GB')}
          {' | '}
          Actual bytes:
          {' '}
          {result.actualBytes?.toLocaleString('en-GB') ?? 'Unavailable'}
        </p>

        {result.category && (
          <p>
            Evidence category:
            {' '}
            {result.category.replace(/_/g, ' ')}
          </p>
        )}
      </div>
    </details>
  )
}

export default function EvidenceVerifier() {
  const [selectedId, setSelectedId] = useState(
    packages[0].publication_id
  )

  const current = packages.find(
    item => item.publication_id === selectedId
  ) ?? packages[0]

  const [fingerprint, setFingerprint] = useState('')
  const [message, setMessage] = useState('')
  const [busy, setBusy] = useState(false)
  const [directResult, setDirectResult] = useState<DirectFingerprintResult | null>(null)
  const [localFile, setLocalFile] = useState<File | null>(null)

  const [composite, setComposite] = useState<3 | 4 | null>(null)
  const [report, setReport] = useState<PackageResult | null>(null)

  const [verificationSource, setVerificationSource] = useState('')

  const controller = useRef<AbortController | null>(null)

  const verifiedDownload = useRef<{
    bytes: Uint8Array
    filename: string
  } | null>(null)

  useEffect(() => {
    return () => controller.current?.abort()
  }, [])

  function clearResults() {
    setComposite(null)
    setDirectResult(null)
    setReport(null)
    setMessage('')
    setVerificationSource('')
    verifiedDownload.current = null
  }

  function selectPublication(id: string) {
    const selected = packages.find(item => item.publication_id === id)

    if (!selected) {
      return
    }

    clearResults()
    setSelectedId(id)
  }

  async function verifyFingerprint(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()

    clearResults()

    const value = fingerprint.trim().toLowerCase()

    if (!/^[a-f0-9]{64}$/.test(value)) {
      setMessage('Enter a complete 64-character SHA-256 fingerprint.')
      return
    }

    const found = findPackageForFingerprint(packages, value, selectedId)

    if (value === nft003Index.commitment.sha256 || (!found && nft003Fingerprint(value))) {
      selectPublication('quantumshield-comparative-v1')
      setComposite(3)
      setBusy(true)
      setVerificationSource('NFT 003 — combined evidence commitment, both stages')
      setMessage('Checking both research stages and original evidence fingerprints...')
      const request = new AbortController()
      controller.current = request
      const timeout = window.setTimeout(() => request.abort(), 60000)
      try {
        const result = await verifyNFT003(url => readPublicPackage(url, request.signal))
        setReport(result)
        setMessage(result.status === 'MATCH' ? 'All 83 committed evidence fingerprints match. Commitment, supplemental archive, receipt and anchor record also match.' : 'Combined evidence not verified. One or more sources could not be verified or differ.')
      } catch {
        setMessage('Combined evidence verification could not complete.')
      } finally {
        window.clearTimeout(timeout)
        controller.current = null
        setBusy(false)
      }
      return
    }

    if (value === nft004Index.commitment.sha256 || (!found && nft004Fingerprint(value))) {
      selectPublication('qsmartselect-f11-comparative')
      setComposite(4)
      setBusy(true)
      setVerificationSource('NFT 004 — consolidated comparative hardware evidence commitment')
      setMessage('Checking all 89 committed evidence fingerprints...')
      const request = new AbortController()
      controller.current = request
      const timeout = window.setTimeout(() => request.abort(), 60000)
      try {
        const result = await verifyNFT004(url => readPublicPackage(url, request.signal))
        setReport(result)
        setMessage(result.status === 'MATCH' ? 'All 89 committed evidence fingerprints match. Commitment, receipt, anchor record and alignment patch also match.' : 'Combined evidence not verified. One or more sources could not be verified or differ.')
      } catch {
        setMessage('Combined evidence verification could not complete.')
      } finally {
        window.clearTimeout(timeout)
        controller.current = null
        setBusy(false)
      }
      return
    }

    if (!found) {
      await verifyOtherPublic(value)
      return
    }

    selectPublication(found.publication_id)

    await verifyOnline(found)
  }

  async function verifyOtherPublic(value: string) {
    setBusy(true)
    setMessage('Checking published reports and public file fingerprints...')
    const request = new AbortController()
    controller.current = request
    const timeout = window.setTimeout(() => request.abort(), 60000)
    const base = import.meta.env.BASE_URL
    const suffix = '?fresh=' + Date.now()
    let unavailable = false
    try {
      let result: DirectFingerprintResult | null = null
      try {
        const bytes = await readPublicPackage(base + 'permanode/status.json' + suffix, request.signal)
        result = await verifyPermanodeFingerprint(bytes, value)
      } catch { unavailable = true }
      if (!result) {
        try {
          const index = await readPublicPackage(base + 'fingerprint-index.json' + suffix, request.signal)
          result = await verifyIndexedFingerprint(index, value, (path, size) => {
            // Bound automatic downloads to protect a visitor's browser. Larger
            // files can still be checked using the local-file option.
            if (size > 256 * 1024 * 1024) throw new Error('Use local-file verification for large files')
            return readPublicPackage(base + path + suffix, request.signal, Math.max(size, 1))
          })
        } catch { unavailable = true }
      }
      setDirectResult(result)
      setMessage(result
        ? (result.status === 'MATCH' ? 'Evidence fingerprint verified.' : 'Evidence not verified. See the result below.')
        : unavailable
          ? 'Evidence not verified. No matching available public record; a public source may be unavailable. You can check the original file locally below.'
          : 'Evidence not verified. No matching public QNOID evidence record. You can check the original file locally below.')
    } finally {
      window.clearTimeout(timeout)
      controller.current = null
      setBusy(false)
    }
  }

  async function verifyLocal() {
    clearResults()
    const value = fingerprint.trim().toLowerCase()
    if (!/^[a-f0-9]{64}$/.test(value) || !localFile) {
      setMessage('Enter a complete SHA-256 fingerprint and select the original file.')
      return
    }
    const file = localFile
    setBusy(true)
    setMessage('Calculating the selected file fingerprint in your browser...')
    try {
      const actual = await sha256(new Uint8Array(await file.arrayBuffer()))
      setDirectResult({ title: file.name, expected: value, actual,
        status: actual === value ? 'MATCH' : 'MISMATCH',
        detail: actual === value
          ? 'The local file matches the supplied fingerprint. This does not establish QNOID registration or the origin of the file.'
          : 'The selected file does not match the supplied fingerprint.' })
      setMessage(actual === value ? 'Local file fingerprint matches.' : 'Local file fingerprint mismatch.')
    } catch {
      setMessage('The local file could not be hashed in this browser. No integrity match has been established.')
    } finally { setBusy(false) }
  }

  function downloadReport(result: DirectFingerprintResult) {
    if (result.status !== 'MATCH' || !result.reportJson) return
    const url = URL.createObjectURL(new Blob([result.reportJson], { type: 'application/json' }))
    const link = document.createElement('a')
    link.href = url
    link.download = 'permanode-verification-' + result.expected + '.json'
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.setTimeout(() => URL.revokeObjectURL(url), 30000)
  }

  async function runPackage(
    load: () => Promise<Uint8Array>,
    source: string,
    allowSave: boolean,
    expected = current
  ) {
    clearResults()
    setBusy(true)
    setVerificationSource(source)
    setMessage('Calculating package and individual file fingerprints...')

    try {
      const data = await load()

      const result = await verifyPackage(data, expected)

      setReport(result)

      if (result.status === 'MATCH' && allowSave) {
        verifiedDownload.current = {
          bytes: data,
          filename: expected.filename,
        }
      }

      setMessage(
        result.status === 'MATCH'
          ? 'All checked evidence matches the trusted catalogue.'
          : result.status === 'MISMATCH'
            ? 'Evidence integrity verification failed.'
            : 'Verification is incomplete. Do not treat this evidence as verified.'
      )
    } catch {
      setReport(await verifyPackage(null, expected))

      setMessage(
        'Evidence unavailable or unreadable. No integrity match has been established.'
      )
    } finally {
      setBusy(false)
    }
  }

  async function verifyOnline(expected = current) {
    const request = new AbortController()

    controller.current = request

    const timeout = window.setTimeout(
      () => request.abort(),
      30000
    )

    try {
      await runPackage(
        () => readPublicPackage(
          expected.download_url, request.signal
        ),
        'Public QNOID evidence package',
        true,
        expected
      )
    } finally {
      window.clearTimeout(timeout)
      controller.current = null
    }
  }

  function saveVerifiedPackage() {
    const verified = verifiedDownload.current

    if (!verified || report?.status !== 'MATCH') {
      return
    }

    const blob = new Blob(
      [Uint8Array.from(verified.bytes).buffer as ArrayBuffer],
      { type: 'application/zip' }
    )

    const url = URL.createObjectURL(blob)

    const link = document.createElement('a')

    link.href = url
    link.download = verified.filename

    document.body.appendChild(link)
    link.click()
    link.remove()

    window.setTimeout(() => URL.revokeObjectURL(url), 30000)
  }

  const matched = report?.files.filter(
    file => file.status === 'MATCH'
  ).length ?? 0

  const payloadMatched = report?.files.filter(
    file => file.category === 'nft_committed_payload' &&
      file.status === 'MATCH'
  ).length ?? 0

  return (
    <section className="panel qnoid-verifier">
      <div className="eyebrow">STAY PARANO1D. VERIFY EVERYTHING.</div>

      <h2>Verify research evidence</h2>

      <p>
        Check whether published research evidence still matches
        its original recorded fingerprints.
      </p>

      <form
        className="qnoid-verify-block"
        onSubmit={verifyFingerprint}
      >
        <label htmlFor="qnoid-fingerprint">
          QNOID evidence SHA-256 fingerprint
        </label>

        <p>
          Paste a research, NFT, report, manifest, snapshot or other public file fingerprint.
          The verifier calculates the fingerprint of the available evidence; an unavailable or unknown record is not verified.
        </p>

        <div className="qnoid-verify-controls">
          <input
            id="qnoid-fingerprint"
            type="text"
            value={fingerprint}
            onChange={event => {
              clearResults()
              setFingerprint(event.target.value)
            }}
            placeholder="Enter 64-character SHA-256 fingerprint"
            autoComplete="off"
            spellCheck={false}
            maxLength={128}
            disabled={busy}
          />

          <button
            className="qnoid-primary-verify"
            type="submit"
            disabled={busy}
          >
            {busy ? 'Verifying...' : 'Verify Evidence'}
          </button>
        </div>
      </form>

      <div className="qnoid-verify-block">
        <label htmlFor="qnoid-local-evidence">Verify any original file locally</label>
        <p>Use the same SHA-256 field above. The file stays in your browser and is not uploaded. A local match checks the bytes, not their origin or registration.</p>
        <div className="qnoid-verify-controls">
          <input id="qnoid-local-evidence" type="file" disabled={busy}
            onChange={event => { clearResults(); setLocalFile(event.target.files?.[0] ?? null) }} />
          <button type="button" className="qnoid-primary-verify" disabled={busy || !localFile} onClick={verifyLocal}>Verify local file</button>
        </div>
      </div>

      {message && (
        <div
          className="experiment-evidence-notice"
          role="status"
          aria-live="polite"
        >
          <p>{message}</p>
        </div>
      )}

      {directResult && (
        <div className="qnoid-verification-result" data-status={directResult.status}>
          <h3>{directResult.status === 'MATCH' ? 'Evidence fingerprint matches' : 'Evidence not verified'}</h3>
          <h4>{directResult.title}</h4>
          <Status status={directResult.status} />
          <p>{directResult.detail}</p>
          <span>Expected SHA-256</span>
          <CopyableFingerprint value={directResult.expected} />
          <span>Calculated SHA-256</span>
          {directResult.actual ? <CopyableFingerprint value={directResult.actual} /> : <span>Not calculated</span>}
          {directResult.status === 'MATCH' && directResult.reportJson && (
            <button type="button" className="qnoid-primary-verify" onClick={() => downloadReport(directResult)}>Download verified report</button>
          )}
        </div>
      )}

      {report && (
        <div
          className="qnoid-verification-result"
          data-status={report.status === 'MATCH' ? 'MATCH' : 'MISMATCH'}
        >
          <h3>
            {report.status === 'MATCH'
              ? 'Evidence verified'
              : 'Evidence not verified'}
          </h3>

          <h4>{current.title}</h4>

          <span
            className="qnoid-verify-status"
            data-status={report.status === 'MATCH' ? 'MATCH' : 'MISMATCH'}
          >
            {report.status === 'MATCH' ? 'VERIFIED' : 'NOT VERIFIED'}
          </span>

          <p>
            {report.status === 'MATCH'
              ? 'No alterations detected against the recorded fingerprints.'
              : 'Do not accept this package as verified.'}
          </p>

          <div className="qnoid-result-counts">
            <strong>
              {composite ? `${payloadMatched}/${composite === 4 ? 89 : 83} unique NFT-committed evidence fingerprints match` : `${matched}/${current.archive_members} package files match`}
            </strong>

            {current.nft_serial !== null && current.nft_serial !== 3 && current.nft_serial !== 4 && !composite && (
              <strong>
                {payloadMatched}/{current.original_payload_count}
                {' '}NFT-committed files match
              </strong>
            )}

            {!composite && current.nft_serial === 4 && <span>Research ZIP only. Use NFT 004's commitment fingerprint to verify the entire 89-record scientific evidence commitment.</span>}
            {!composite && (current.nft_serial === 3 || current.publication_id === 'quantumshield-comparative-baseline') && <span>Original package only. Use NFT 003's commitment fingerprint to verify both stages together.</span>}
          </div>

          {report.error && (
            <p className="qnoid-verify-warning">{report.error}</p>
          )}

          {report.unexpectedFiles.length > 0 && (
            <div className="qnoid-verify-warning">
              <strong>Unexpected archive files</strong>
              <ul>
                {report.unexpectedFiles.map(name => (
                  <li key={name}>{name}</li>
                ))}
              </ul>
            </div>
          )}

          {report.status === 'MATCH' &&
            verifiedDownload.current && (
              <button
                type="button"
                className="qnoid-primary-verify"
                onClick={saveVerifiedPackage}
              >
                Download verified research package
              </button>
            )}

          <details className="experiment-evidence-details">
            <summary>Detailed verification results</summary>

            <p>{verificationSource}</p>

            <p>
              Independent blockchain authentication:
              {' '}
              {current.nft_serial === null
                ? 'Not applicable'
                : 'NOT PERFORMED'}
            </p>

            <FileDetails result={report.archive} />

            <div className="qnoid-verify-block">
              {report.files.map(result => (
                <FileDetails key={result.path} result={result} />
              ))}
            </div>
          </details>
        </div>
      )}

      <section className="qnoid-integrity-examples">
        <h2>Why Evidence Integrity Matters</h2>

        <p>
          Scientific research depends on trust, transparency
          and the preservation of original results.
          Even a small change to a protected file can
          invalidate its digital fingerprint.
        </p>

        <h3>What could evidence tampering look like?</h3>

        <ul className="qnoid-tampering-examples">
          <li>
            <span>
              Changing an experimental success rate
              from 85% to 95%.
            </span>
            <Status status="MISMATCH" />
          </li>

          <li>
            <span>
              Rewriting a research report to exaggerate
              its conclusions.
            </span>
            <Status status="MISMATCH" />
          </li>

          <li>
            <span>
              Removing an experiment that produced
              unfavourable results.
            </span>
            <span className="qnoid-verify-status" data-status="MISMATCH">
              MISSING EVIDENCE
            </span>
          </li>

          <li>
            <span>Modifying the original research software.</span>
            <Status status="MISMATCH" />
          </li>

          <li>
            <span>Replacing the original evidence NFT artwork.</span>
            <Status status="MISMATCH" />
          </li>

          <li>
            <span>Adding fabricated results to an evidence package.</span>
            <span className="qnoid-verify-status" data-status="MISMATCH">
              UNEXPECTED FILE
            </span>
          </li>

          <li>
            <span>Preserving all original package bytes unchanged.</span>
            <Status status="MATCH" />
          </li>
        </ul>

        <p className="science-chart-note">
          These are illustrative examples, not reported incidents.
          A fingerprint mismatch detects a difference but cannot
          establish whether a change was deliberate or accidental.
        </p>

        <p>
          QNOID checks published evidence against its recorded
          SHA-256 fingerprints. Our Scientific Evidence NFTs
          provide an additional blockchain reference to the
          original research commitments.
        </p>

        <p>
          Matching fingerprints establish evidence integrity
          against the recorded reference, not independent proof
          of scientific correctness, hardware origin or blockchain authenticity.
        </p>

        <strong>
          Don't simply trust the results. Verify the evidence.
        </strong>

        <div className="eyebrow">
          STAY PARANO1D. VERIFY EVERYTHING.
        </div>
      </section>


    </section>
  )
}
