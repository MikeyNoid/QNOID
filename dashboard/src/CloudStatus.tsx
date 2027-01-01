import { useEffect, useState, useRef } from 'react'
import './CloudStatus.css'

type ArchiveCoverage = {
  startHeight: number
  endHeight: number
  acceptedHeights: number
  unacceptedHeights: number
  bodyCoveragePercent: number
  nftEraStartHeight: number
  nftEraUnacceptedHeights: number
  nftEraContiguous: boolean
}

type TraceStatus = {
  schema: 'qnoid-trace-public-status-v1'
  publishedUtc: string
  collectionCycleUtc: string
  archiveSnapshotUtc: string
  collectionCatalogue: number
  advancedCollections: number
  basicCollections: number
  monitorIntervalSeconds: number
  reconciliationIntervalSeconds: number
  archiveCoverage: ArchiveCoverage
  publicInteractiveAnalysisEnabled: false
}

const count = (value: unknown): value is number =>
  typeof value === 'number' && Number.isSafeInteger(value) && value >= 0

const validDate = (value: unknown): value is string =>
  typeof value === 'string' && Number.isFinite(Date.parse(value))

export const cloudNumber = (value: number) => value.toLocaleString('en-GB')

export const cloudDate = (value: string) =>
  new Date(value).toLocaleString('en-GB', {
    timeZone: 'UTC', dateStyle: 'medium', timeStyle: 'short'
  }) + ' UTC'

function validTrace(value: unknown): value is TraceStatus {
  if (!value || typeof value !== 'object') return false
  const s = value as Partial<TraceStatus>
  const c = s.archiveCoverage

  return s.schema === 'qnoid-trace-public-status-v1'
    && validDate(s.publishedUtc)
    && validDate(s.collectionCycleUtc)
    && validDate(s.archiveSnapshotUtc)
    && count(s.collectionCatalogue)
    && count(s.advancedCollections)
    && count(s.basicCollections)
    && s.advancedCollections + s.basicCollections <= s.collectionCatalogue
    && s.monitorIntervalSeconds === 120
    && s.reconciliationIntervalSeconds === 14400
    && s.publicInteractiveAnalysisEnabled === false
    && !!c
    && count(c.startHeight)
    && count(c.endHeight)
    && c.endHeight >= c.startHeight
    && count(c.acceptedHeights)
    && count(c.unacceptedHeights)
    && c.acceptedHeights + c.unacceptedHeights === c.endHeight - c.startHeight + 1
    && Number.isFinite(c.bodyCoveragePercent)
    && c.bodyCoveragePercent >= 0
    && c.bodyCoveragePercent <= 100
    && count(c.nftEraStartHeight)
    && count(c.nftEraUnacceptedHeights)
    && typeof c.nftEraContiguous === 'boolean'
}

export function CloudLiveBadge({
  publishedUtc, error, label, maxAgeMs = 18000000
}: {
  publishedUtc?: string
  error: boolean
  label: string
  maxAgeMs?: number
}) {
  const [now, setNow] = useState(Date.now)

  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), Math.min(60000, maxAgeMs / 3))
    return () => window.clearInterval(timer)
  }, [maxAgeMs])

  const age = publishedUtc ? now - Date.parse(publishedUtc) : Infinity
  const fresh = !error && age >= -300000 && age <= maxAgeMs
  const message = fresh ? label
    : error ? (maxAgeMs <= 30000 ? 'Live feed unavailable' : 'Snapshot update unavailable')
    : publishedUtc ? (maxAgeMs <= 30000 ? 'Live feed refresh overdue' : 'Snapshot refresh overdue')
    : 'Checking verified status'

  return <span role="status" className={'cloud-live-indicator ' + (fresh ? 'cloud-fresh' : 'cloud-waiting')}>
    <i aria-hidden="true" />{message}
  </span>
}

export function useTraceStatus() {
  const [status, setStatus] = useState<TraceStatus | null>(null)
  const [error, setError] = useState(false)

  useEffect(() => {
    let active = true
    let latest = 0
    let controller: AbortController | null = null

    async function refresh() {
      if (!active || controller || document.visibilityState !== 'visible') return
      controller = new AbortController()
      const timeout = window.setTimeout(() => controller?.abort(), 15000)

      try {
        const response = await fetch(
          (import.meta.env.VITE_QNOID_PREVIEW === "1" ? import.meta.env.BASE_URL : "https://live.qnoid.org/") + 'trace/status.json?fresh=' + Date.now(),
          { cache: 'no-store', signal: controller.signal }
        )
        if (!response.ok) throw new Error('Trace snapshot unavailable')
        const next: unknown = await response.json()
        if (!validTrace(next)) throw new Error('Invalid Trace snapshot')
        const published = Date.parse(next.publishedUtc)
        if (published < latest) throw new Error('Outdated Trace snapshot')

        if (active) {
          latest = published
          setStatus(next)
          setError(false)
        }
      } catch {
        if (active) setError(true)
      } finally {
        window.clearTimeout(timeout)
        controller = null
      }
    }

    const check = () => { void refresh() }
    check()
    const timer = window.setInterval(check, 60000)
    document.addEventListener('visibilitychange', check)
    window.addEventListener('focus', check)
    window.addEventListener('online', check)

    return () => {
      active = false
      controller?.abort()
      window.clearInterval(timer)
      document.removeEventListener('visibilitychange', check)
      window.removeEventListener('focus', check)
      window.removeEventListener('online', check)
    }
  }, [])

  return { status, error }
}


export type PermanodeLive = {
  schema: 'qnoid-permanode-live-v1'
  observedUtc: string
  historicalEndHeight: number
  latestRecordedHeight: number
  additionalLiveBlocks: number
  additionalLiveTransactionSummaries?: number
  liveRanges: [number, number][]
  recordingIntervalSeconds: number
}

function validPermanodeLive(value: unknown): value is PermanodeLive {
  if (!value || typeof value !== 'object') return false
  const s = value as Partial<PermanodeLive>

  if (
    s.schema !== 'qnoid-permanode-live-v1'
    || !validDate(s.observedUtc)
    || s.historicalEndHeight !== 436128
    || !count(s.latestRecordedHeight)
    || !count(s.additionalLiveBlocks)
    || (s.additionalLiveTransactionSummaries !== undefined && !count(s.additionalLiveTransactionSummaries))
    || s.recordingIntervalSeconds !== 5
    || !Array.isArray(s.liveRanges)
    || s.liveRanges.length === 0
  ) return false

  let end: number = s.historicalEndHeight
  let total = 0

  for (const range of s.liveRanges) {
    if (!Array.isArray(range) || range.length !== 2) return false
    const [a, b] = range

    if (!count(a) || !count(b) || a <= end || b < a) return false

    total += b - a + 1
    end = b
  }

  return end === s.latestRecordedHeight && total === s.additionalLiveBlocks
}

export function usePermanodeLive() {
  const [live, setLive] = useState<PermanodeLive | null>(null)
  const [error, setError] = useState(false)

  useEffect(() => {
    let active = true
    let latest = 0
    let controller: AbortController | null = null

    const url = import.meta.env.VITE_QNOID_PREVIEW === '1'
      ? 'http://127.0.0.1:5181/live.json'
      : 'https://live.qnoid.org/live.json'

    async function refresh() {
      if (!active || controller || document.visibilityState !== 'visible') return

      controller = new AbortController()
      const timeout = window.setTimeout(() => controller?.abort(), 4000)

      try {
        const response = await fetch(url, {
          cache: 'no-store',
          signal: controller.signal
        })

        if (!response.ok) throw new Error('Live feed unavailable')

        const next: unknown = await response.json()

        if (!validPermanodeLive(next)) throw new Error('Invalid live feed')

        const observed = Date.parse(next.observedUtc)

        if (observed < latest || observed > Date.now() + 300000) {
          throw new Error('Invalid live observation timestamp')
        }

        if (active) {
          latest = observed
          setLive(next)
          setError(false)
        }
      } catch {
        if (active) setError(true)
      } finally {
        window.clearTimeout(timeout)
        controller = null
      }
    }

    const check = () => { void refresh() }

    check()

    const timer = window.setInterval(check, 5000)

    document.addEventListener('visibilitychange', check)
    window.addEventListener('focus', check)
    window.addEventListener('online', check)

    return () => {
      active = false
      controller?.abort()
      window.clearInterval(timer)
      document.removeEventListener('visibilitychange', check)
      window.removeEventListener('focus', check)
      window.removeEventListener('online', check)
    }
  }, [])

  return { live, error }
}

export function LiveNumber({ value }: { value: number }) {
  const ref = useRef<HTMLElement>(null)
  const previous = useRef(value)

  useEffect(() => {
    if (previous.current === value) return

    previous.current = value

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return

    const animation = ref.current?.animate([
      { textShadow: '0 0 0 transparent', transform: 'scale(1)' },
      { textShadow: '0 0 24px #73FEC4', transform: 'scale(1.045)', offset: .25 },
      { textShadow: '0 0 0 transparent', transform: 'scale(1)' }
    ], {
      duration: 1200,
      easing: 'ease-in-out'
    })

    return () => animation?.cancel()
  }, [value])

  return <strong ref={ref} className="cloud-live-number">
    {cloudNumber(value)}
  </strong>
}
