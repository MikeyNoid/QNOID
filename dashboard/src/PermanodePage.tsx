import { useEffect, useState } from 'react'
import QnoidIcon from './QnoidIcon'
import { CloudLiveBadge, LiveNumber, usePermanodeLive, type PermanodeLive } from './CloudStatus'
import CopyableFingerprint from './research/components/CopyableFingerprint'
import './PermanodePage.css'

type ArchiveRange = {
  start: number; end: number; captured: number; bodyReported: number;
  partial: number; transactionSummaries: number; responseBytes: number;
  latestCapturedHeight: number | null; lastAcquiredUtc: string | null;
  verification: { checked: number; reportUtc: string; reportSha256: string; identityCheckedUtc?: string; method?: 'full' | 'unchanged' } | null;
}
type Status = {
  schema: 'qnoid-permanode-public-status-v2'; publishedUtc: string;
  earlier: ArchiveRange; original: ArchiveRange;
  coverage: Coverage;
  live: { firstCapturedHeight: number | null; lastCapturedHeight: number | null; distinctCapturedHeights: number } | null;
}
const number = (n: number) => n.toLocaleString('en-GB')
const target = (r: ArchiveRange) => r.end - r.start + 1
const date = (value: string | null) => value ? new Date(value).toLocaleString('en-GB', { timeZone: 'UTC', dateStyle: 'medium', timeStyle: 'short' }) + ' UTC' : 'Not recorded'
const validCount = (x: unknown): x is number => typeof x === 'number' && Number.isSafeInteger(x) && x >= 0
function validRange(r: ArchiveRange | undefined, start: number, end: number) {
  return !!r && r.start === start && r.end === end && [r.captured, r.bodyReported, r.partial, r.transactionSummaries, r.responseBytes].every(validCount) && r.captured <= target(r) && r.captured === r.bodyReported + r.partial
}
function validStatus(s: Status): boolean {
  return !!s && s.schema === 'qnoid-permanode-public-status-v2' && Number.isFinite(Date.parse(s.publishedUtc)) && validRange(s.earlier, 107822, 279369) && validRange(s.original, 279370, 436128) && (s.live === null || (!!s.live && validCount(s.live.distinctCapturedHeights))) && validCoverage(s.coverage) && s.coverage.counts.historical === s.earlier.bodyReported + s.original.bodyReported && s.coverage.counts.partial === s.earlier.partial + s.original.partial && s.coverage.counts.live <= (s.live?.distinctCapturedHeights ?? 0)
}
type SegmentKind = 'historical' | 'partial' | 'live' | 'missing'
type Segment = [number, number, SegmentKind]
type Coverage = {
  startHeight: number; endHeight: number;
  firstCapturedHeight: number | null; latestRecordedHeight: number | null;
  segments: Segment[]; counts: Record<SegmentKind, number>;
}
const segmentKinds = ['historical', 'partial', 'live', 'missing'] as const
function validCoverage(c: Coverage | undefined) {
  if (!c || c.startHeight !== 0 || !validCount(c.endHeight) || !Array.isArray(c.segments) || !c.counts) return false
  let cursor = 0
  let first: number | null = null
  let last: number | null = null
  const counts = { historical: 0, partial: 0, live: 0, missing: 0 }
  for (const row of c.segments) {
    if (!Array.isArray(row) || row.length !== 3) return false
    const [a, b, kind] = row
    if (!validCount(a) || !validCount(b) || a !== cursor || b < a || b > c.endHeight || !segmentKinds.includes(kind)) return false
    counts[kind] += b - a + 1
    if (kind !== 'missing') { first ??= a; last = b }
    cursor = b + 1
  }
  return cursor === c.endHeight + 1 && first === c.firstCapturedHeight && last === c.latestRecordedHeight && segmentKinds.every(k => counts[k] === c.counts[k])
}
const kindLabel: Record<SegmentKind, string> = {
  historical: 'Historical block bodies', partial: 'Partial responses', live: 'Live recorder', missing: 'Unavailable or not yet recovered'
}
function MilestoneTitle({ id, label, description }: { id: string; label: string; description: string }) {
  const [open, setOpen] = useState(false)
  return <span className="pn-info">
    <button type="button" className="pn-info-title" aria-describedby={id}
      onClick={() => setOpen(v => !v)} onBlur={() => setOpen(false)}
      onKeyDown={e => { if (e.key === 'Escape') { setOpen(false); e.currentTarget.blur() } }}>
      {label}<span className="pn-info-icon" aria-hidden="true">i</span>
    </button>
    <span id={id} role="tooltip" className={`pn-info-bubble${open ? ' pn-info-open' : ''}`}>{description}</span>
  </span>
}

function extendLiveCoverage(snapshot: Status, live: PermanodeLive): Status {
  if (snapshot.original.end !== live.historicalEndHeight) return snapshot

  const segments: Segment[] = []
  const counts = { historical: 0, partial: 0, live: 0, missing: 0 }

  function add(a: number, b: number, kind: SegmentKind) {
    if (a > b) return
    counts[kind] += b - a + 1
    const last = segments[segments.length - 1]

    if (last && last[2] === kind && last[1] + 1 === a) {
      last[1] = b
    } else {
      segments.push([a, b, kind])
    }
  }

  for (const [a, b, kind] of snapshot.coverage.segments) {
    if (a <= live.historicalEndHeight) {
      add(a, Math.min(b, live.historicalEndHeight), kind)
    }
  }

  let cursor = live.historicalEndHeight + 1

  for (const [a, b] of live.liveRanges) {
    add(cursor, a - 1, 'missing')
    add(a, b, 'live')
    cursor = b + 1
  }

  const overlap = (snapshot.live?.distinctCapturedHeights ?? 0)
    - snapshot.coverage.counts.live

  const combined: Status = {
    ...snapshot,
    coverage: {
      ...snapshot.coverage,
      endHeight: live.latestRecordedHeight,
      latestRecordedHeight: live.latestRecordedHeight,
      segments,
      counts
    },
    live: {
      firstCapturedHeight: snapshot.live?.firstCapturedHeight ?? live.liveRanges[0][0],
      lastCapturedHeight: live.latestRecordedHeight,
      distinctCapturedHeights: overlap + live.additionalLiveBlocks
    }
  }

  return validStatus(combined) ? combined : snapshot
}

function Timeline({ status, liveUtc, liveError }: {
  status: Status
  liveUtc?: string
  liveError: boolean
}) {
  const c = status.coverage
  const scale = c.endHeight + 1
  const markers: { height: number; label: string; kind: string; description: string; short?: string }[] = [
    { height: 0, label: 'Genesis', kind: 'genesis', description: 'The Parano1d blockchain began on 21 August 2026 at 16:00 UTC. This is a documented network milestone, not a claim that our archive contains genesis.' },
    { height: 95125, label: 'v1.1 activation', kind: 'v11', short: 'v1.1', description: 'Protocol upgrade introducing mining difficulty improvements, compressed proofs and increased block capacity. This is a documented activation height before our earliest recovered range.' },
    ...(c.firstCapturedHeight !== null ? [{ height: c.firstCapturedHeight, label: 'Earliest archived block', kind: 'archive', description: 'The first block height currently recorded in our archive. Earlier history may still be unavailable.' }] : []),
    { height: 210537, label: 'v2.0 activation', kind: 'v20', short: 'v2.0', description: 'Proof-native contracts, a 30-second target block interval and revised issuance rules.' },
    { height: 279370, label: 'Native Finance & NFT activation', kind: 'nft', short: 'NFT activation', description: 'Native Finance and NFTs activated with token launches, native decentralised exchange functionality, bonding curves and NFT marketplace operations.' },
    ...(status.live?.firstCapturedHeight != null ? [{ height: status.live.firstCapturedHeight, label: 'Live recorder begins', kind: 'recorder', description: 'The earliest block height recorded by our live recorder.' }] : []),
    ...(c.latestRecordedHeight !== null ? [{ height: c.latestRecordedHeight, label: 'Latest recorded block', kind: 'latest', description: 'The latest recorded block, not necessarily the current network tip.' }] : [])
  ].filter(m => m.height <= c.endHeight).sort((a,b) => a.height-b.height)
  const recovered = c.counts.historical + c.counts.live
  const rangeCount = c.firstCapturedHeight !== null && c.latestRecordedHeight !== null ? c.latestRecordedHeight - c.firstCapturedHeight + 1 : 0
  const reviewWithinRange = Math.max(0, rangeCount - recovered)
  return <section className="panel pn-timeline">
    <div className="pn-timeline-intro">
      <div><h2>Blockchain history</h2>
        <p>{c.firstCapturedHeight !== null && c.latestRecordedHeight !== null ? <>Archive observations from block <strong>{number(c.firstCapturedHeight)}</strong> to <strong>{number(c.latestRecordedHeight)}</strong>.</> : 'Awaiting captured archive observations.'}</p>
      </div>
      <div className="pn-timeline-total">{c.latestRecordedHeight !== null ? <LiveNumber value={c.latestRecordedHeight} /> : <strong>Not published</strong>}<span>Latest recorded block</span></div>
    </div>
    <div className="hero-tags pn-timeline-live"><CloudLiveBadge publishedUtc={liveUtc} error={liveError} maxAgeMs={30000} label="LIVE · CLOUD RECORDING" /></div>
    <div className="pn-graph" role="group" aria-label={`Blockchain timeline from genesis to block ${number(c.endHeight)}. ${number(c.counts.historical)} historical block bodies, ${number(c.counts.live)} additional live bodies, ${number(c.counts.partial)} partial and ${number(c.counts.missing)} unavailable or not yet recovered.`}>
      <div className="pn-graph-endpoints"><span>Genesis · 0</span><span>Block {number(c.endHeight)}</span></div>
      <div className="pn-chain-line">
        {c.segments.map(([a,b,k]) => <span key={a} className={`pn-segment pn-segment--${k}${(b-a+1)/scale > 0.005 && (k === 'historical' || k === 'live') ? ' pn-flow' : ''}`} style={{ left: `${a/scale*100}%`, width: `${(b-a+1)/scale*100}%` }} title={`${number(a)}–${number(b)} · ${kindLabel[k]}`} />)}
      </div>
      <div className="pn-marker-track">
        {markers.map(m => <span key={m.kind} className={`pn-marker pn-marker--${m.kind}`} style={{left:`${m.height/Math.max(c.endHeight,1)*100}%`}}><i aria-hidden="true" />{m.short && <span className="pn-activation-label"><MilestoneTitle id={`graph-info-${m.kind}`} label={m.short + ' - ' + number(m.height)} description={m.description}/></span>}</span>)}
      </div>
    </div>
    <div className="pn-legend" aria-label="Coverage legend">{segmentKinds.filter(k => c.counts[k] > 0).map(k => <span key={k}><i className={`pn-swatch pn-segment--${k}`} />{kindLabel[k]} <strong>{number(c.counts[k])}</strong></span>)}</div>
    <p className="pn-green-key"><i aria-hidden="true" /><span><strong>Everything in green is historical blockchain data stored in our archive.</strong> Purple represents additional live-recorded blocks; amber marks partial responses and grey marks unavailable or not yet recovered history.</span></p>
    <div className="pn-milestones">{markers.map(m => <div key={m.kind} className={`pn-milestone pn-milestone--${m.kind}`}><MilestoneTitle id={`card-info-${m.kind}`} label={m.label} description={m.description}/><strong>{number(m.height)}</strong></div>)}</div>
    <div className="pn-timeline-note"><span>{reviewWithinRange > 0 ? `${number(reviewWithinRange)} heights within the observed range have missing or partial bodies.` : rangeCount ? 'All heights in the observed range have recorded bodies.' : 'No observed range to assess yet.'} The timeline represents recorded evidence, not a claim of independent transaction inclusion or lifetime completeness.</span></div>
    <details className="pn-details pn-verification"><summary>Evidence verification</summary>
      {[['Earlier history',status.earlier],['Original historical archive',status.original]].map(([label,range]) => {
        const r = range as ArchiveRange
        return <div key={label as string}><h4>{label as string}</h4>{r.verification ? <><p>{number(r.verification.checked)} block records checked. SQLite and evidence integrity passed on {date(r.verification.reportUtc)}.</p>{r.verification.identityCheckedUtc && <p>{r.verification.method === 'unchanged' ? 'Archive database and WAL fingerprints match the verified snapshot as of ' : 'Archive database and WAL fingerprints confirmed on '}{date(r.verification.identityCheckedUtc)}.</p>}{r.partial > 0 && <p>{number(r.partial)} partial responses remain. Verification confirms the preserved records and their integrity.</p>}<p>Verification report SHA-256:</p><CopyableFingerprint value={r.verification.reportSha256} /></> : <p>Full evidence verification not yet recorded for this snapshot.</p>}</div>
      })}
    </details>
  </section>
}
export default function PermanodePage() {
  const [snapshot, setStatus] = useState<Status | null>(null)
  const { live, error: liveError } = usePermanodeLive()
  const [error, setError] = useState(false)
  useEffect(() => {
    let active = true
    let latestPublished = 0
    let controller: AbortController | null = null
    let timeout = 0
    async function refresh() {
      if (!active || controller || document.visibilityState !== 'visible') return
      controller = new AbortController()
      timeout = window.setTimeout(() => controller?.abort(), 15_000)
      try {
        const url = `${import.meta.env.VITE_QNOID_PREVIEW === "1" ? import.meta.env.BASE_URL : "https://live.qnoid.org/"}permanode/status.json?fresh=${Date.now()}`
        const res = await fetch(url, { cache: 'no-store', signal: controller.signal })
        if (!res.ok) throw new Error('Snapshot unavailable')
        const data: Status = await res.json()
        if (!validStatus(data)) throw new Error('Invalid snapshot')
        const published = Date.parse(data.publishedUtc)
        if (published < latestPublished) throw new Error('Outdated snapshot')
        if (active) {
          latestPublished = published
          setStatus(data)
          setError(false)
        }
      } catch { if (active) setError(true) }
      finally {
        window.clearTimeout(timeout)
        controller = null
      }
    }
    const check = () => { void refresh() }
    check()
    const timer = window.setInterval(check, 60_000)
    document.addEventListener('visibilitychange', check)
    window.addEventListener('focus', check)
    window.addEventListener('pageshow', check)
    window.addEventListener('online', check)
    return () => {
      active = false
      controller?.abort()
      window.clearTimeout(timeout)
      window.clearInterval(timer)
      document.removeEventListener('visibilitychange', check)
      window.removeEventListener('focus', check)
      window.removeEventListener('pageshow', check)
      window.removeEventListener('online', check)
    }
  }, [])
  const eligible = snapshot && live
    && Date.parse(live.observedUtc) >= Date.parse(snapshot.publishedUtc)
    ? live : null
  const status = snapshot && eligible ? extendLiveCoverage(snapshot, eligible) : snapshot
  const liveUtc = status !== snapshot && eligible ? eligible.observedUtc : undefined

  const captured = status ? status.earlier.captured + status.original.captured : 0
  const liveTransactions = liveUtc ? eligible?.additionalLiveTransactionSummaries : undefined
  const transactionSummaries = status && liveTransactions !== undefined
    ? status.earlier.transactionSummaries + status.original.transactionSummaries + liveTransactions
    : null
  const partial = status ? status.earlier.partial + status.original.partial : 0
  return <div className="pn-page">
    <section className="hero pn-hero"><div className="eyebrow">PARANO1D · BLOCKCHAIN ARCHIVE</div><div className="pn-hero-title"><QnoidIcon name="compute" size={42} /><h1>QNOID <span>Permanode</span></h1></div><p>Now operating on dedicated cloud infrastructure, continuously recording and preserving Parano1d blockchain history for independent research and verification.</p><div className="hero-tags"><CloudLiveBadge publishedUtc={liveUtc} error={liveError} maxAgeMs={30000} label="LIVE · CLOUD RECORDING" /><span>Read-only public overview</span><span>Historical recovery + live recording</span></div></section>
    {error && <p className="notice" role="status">{status ? 'The latest refresh could not be loaded. Showing the last published snapshot below.' : 'The public statistics snapshot is not available yet.'}</p>}
    {status ? <>
      <div className="section-heading"><h2>Archive overview</h2><span className="muted">Reconciled snapshot: {date(status.publishedUtc)}</span></div>
      <div className="pn-metrics">
        <div className="panel pn-metric"><span>Latest recorded block</span>{status.coverage.latestRecordedHeight != null ? <LiveNumber value={status.coverage.latestRecordedHeight} /> : <strong>Not published</strong>}</div>
        <div className="panel pn-metric"><span>Transaction summaries</span>{transactionSummaries !== null && validCount(transactionSummaries) ? <LiveNumber value={transactionSummaries} /> : <strong aria-label="Transaction total unavailable">—</strong>}<small>Since block {number(status.earlier.start)}</small></div>
        <div className="panel pn-metric"><span>Partial responses</span><strong>{number(partial)}</strong></div>
        <div className="panel pn-metric"><span>Historical blocks captured</span><strong>{number(captured)}</strong></div>
      </div>
      <section className="panel cloud-data-panel">
        <h2>Continuous blockchain recording</h2>
        <div className="cloud-metrics">
          <div className="cloud-metric">
            <LiveNumber value={status.coverage.counts.historical + status.coverage.counts.live} />
            <span>Combined recorded block bodies</span>
          </div>
          <div className="cloud-metric cloud-lavender">
            <LiveNumber value={status.coverage.counts.live} />
            <span>Additional live-recorded blocks</span>
          </div>
          <div className="cloud-metric">
            <strong>24/7</strong><span>Continuous cloud recording</span>
          </div>
        </div>
        <p>Native blockchain recording and Permanode indexing operate independently of local computers. Historical and live evidence is reconciled automatically every four hours.</p>
        <p className="cloud-note">Live block statistics refresh every five seconds. Historical gaps and partial responses remain visible below.</p>
      </section>
      {liveUtc && <p className="cloud-note">Latest verified recorder observation: {new Date(liveUtc).toLocaleString('en-GB', { timeZone: 'UTC', dateStyle: 'medium', timeStyle: 'medium' })} UTC</p>}
      <Timeline status={status} liveUtc={liveUtc} liveError={liveError} />

    </> : !error ? <p className="muted" role="status">Loading published archive statistics…</p> : null}
    <section className="panel pn-access"><div><h2>Request archive access</h2><p>Historical datasets are available on request for developers, researchers and the Parano1d community. This page publishes only archive statistics; individual block and wallet lookup is not yet enabled. No database or bulk evidence files are distributed through the dashboard.</p></div><a className="pn-contact" href="https://x.com/QNOIDresearch" target="_blank" rel="noopener noreferrer">Contact @QNOIDresearch on X ↗</a></section>
  </div>
}
