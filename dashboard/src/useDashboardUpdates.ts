import { useEffect, useState } from 'react'

const refreshInterval = 60_000
const retryDelay = 120_000
const validBuild = (value: unknown): value is string =>
  typeof value === 'string' && /^[a-f0-9]{64}$/.test(value)
const releaseKey = 'qnoid-release'
const retryKey = 'qnoid-release-attempt'

function editingOrUnsavedInput() {
  const active = document.activeElement
  if (active?.matches('input:not([readonly]), textarea:not([readonly]), select, [contenteditable="true"]')) return true
  return Array.from(document.querySelectorAll<HTMLInputElement | HTMLTextAreaElement | HTMLSelectElement>('input:not([type="hidden"]):not([readonly]), textarea:not([readonly]), select')).some(control => {
    if (control instanceof HTMLInputElement) {
      if (control.type === 'file') return !!control.files?.length
      if (control.type === 'checkbox' || control.type === 'radio') return control.checked !== control.defaultChecked
      if (['button', 'submit', 'reset'].includes(control.type)) return false
    }
    if (control instanceof HTMLSelectElement) return control.selectedIndex !== Math.max(0, Array.from(control.options).findIndex(option => option.defaultSelected))
    return !!control.value.trim()
  })
}

function reloadRelease(buildId: string) {
  const url = new URL(window.location.href)
  url.searchParams.set(releaseKey, buildId)
  url.searchParams.set(retryKey, String(Date.now()))
  // Retain the current SPA view and back/forward history when refreshing.
  window.history.replaceState(window.history.state, '', url)
  window.location.reload()
}

export default function useDashboardUpdates(disabled: boolean) {
  const [pendingBuild, setPendingBuild] = useState<string | null>(null)
  useEffect(() => {
    const currentBuild = document.querySelector<HTMLMetaElement>('meta[name="qnoid-build"]')?.content
    const builtAt = Date.parse(document.querySelector<HTMLMetaElement>('meta[name="qnoid-built-at"]')?.content ?? '')
    if (disabled || !validBuild(currentBuild) || !Number.isFinite(builtAt)) return

    // Remove our temporary cache-busting parameters only after the new
    // HTML shell is actually loaded.
    const currentUrl = new URL(window.location.href)
    if (currentUrl.searchParams.get(releaseKey) === currentBuild) {
      currentUrl.searchParams.delete(releaseKey)
      currentUrl.searchParams.delete(retryKey)
      window.history.replaceState(window.history.state, '', currentUrl)
    }
    let active = true
    let running = false
    let controller: AbortController | null = null
    let timeout = 0

    async function check() {
      if (!active || running || document.visibilityState !== 'visible') return
      running = true
      controller = new AbortController()
      timeout = window.setTimeout(() => controller?.abort(), 15_000)
      try {
        const url = `${import.meta.env.BASE_URL}dashboard-release.json?fresh=${Date.now()}`
        const response = await fetch(url, { cache: 'no-store', signal: controller.signal })
        if (!response.ok) return
        const release = await response.json()
        if (!active || document.visibilityState !== 'visible' || release.schema !== 'qnoid-dashboard-release-v1' || !validBuild(release.buildId)) return
        if (release.buildId === currentBuild) { setPendingBuild(null); return }
        const releaseTime = Date.parse(release.builtAt)
        if (!Number.isFinite(releaseTime) || releaseTime < builtAt) return
        const target = new URL(window.location.href)
        const previousAttempt = Number(target.searchParams.get(retryKey))
        const recentlyTried = target.searchParams.get(releaseKey) === release.buildId && Date.now() - previousAttempt < retryDelay
        if (editingOrUnsavedInput() || recentlyTried) {
          setPendingBuild(release.buildId)
          return
        }
        reloadRelease(release.buildId)
      } catch {
        // Stay on the working dashboard if the network or manifest is unavailable.
      } finally {
        window.clearTimeout(timeout)
        controller = null
        running = false
      }
    }
    const refresh = () => { void check() }
    refresh()
    const timer = window.setInterval(refresh, refreshInterval)
    document.addEventListener('visibilitychange', refresh)
    window.addEventListener('focus', refresh)
    window.addEventListener('pageshow', refresh)
    window.addEventListener('online', refresh)
    return () => {
      active = false
      controller?.abort()
      window.clearTimeout(timeout)
      window.clearInterval(timer)
      document.removeEventListener('visibilitychange', refresh)
      window.removeEventListener('focus', refresh)
      window.removeEventListener('pageshow', refresh)
      window.removeEventListener('online', refresh)
    }
  }, [disabled])

  return {
    updateAvailable: pendingBuild !== null,
    reload: () => { if (pendingBuild) reloadRelease(pendingBuild) },
  }
}
