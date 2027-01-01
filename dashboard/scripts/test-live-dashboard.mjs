/**
 * Read-only release regression check. Requires Node 24+ and a local Chrome/Edge.
 * Real public snapshots seed the test; deterministic changes are intercepted
 * only inside the isolated browser, never published to the live feed.
 */
import assert from 'node:assert/strict'
import { spawn } from 'node:child_process'
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { join, resolve } from 'node:path'
import { preview } from 'vite'

const output = resolve(process.argv[2] ?? 'live-dashboard-test')
mkdirSync(output, { recursive: true })
const sleep = ms => new Promise(r => setTimeout(r, ms))
async function until(check, label, timeout = 20000) {
  const end = Date.now() + timeout
  while (Date.now() < end) {
    const result = await check()
    if (result) return result
    await sleep(100)
  }
  throw new Error('Timed out: ' + label)
}
const candidates = [
  process.env.QNOID_BROWSER,
  ...[process.env.ProgramFiles, process.env['ProgramFiles(x86)'], process.env.LOCALAPPDATA].filter(Boolean)
    .flatMap(dir => [join(dir, 'Google', 'Chrome', 'Application', 'chrome.exe'), join(dir, 'Microsoft', 'Edge', 'Application', 'msedge.exe')]),
  '/usr/bin/chromium', '/usr/bin/google-chrome'
].filter(Boolean)
const executable = candidates.find(existsSync)
assert(executable, 'Set QNOID_BROWSER to an installed Chrome or Edge executable')

const endpoint = 'https://live.qnoid.org'
async function fetchJson(path) {
  const res = await fetch(endpoint + path + '?test=' + Date.now(), {
    cache: 'no-store', signal: AbortSignal.timeout(15000)
  })
  assert(res.ok, path + ': HTTP ' + res.status)
  return res.json()
}
const [permanode, trace] = await Promise.all([
  fetchJson('/permanode/status.json'),
  fetchJson('/trace/status.json')
])
const realLive = await fetchJson('/live.json')
assert.equal(realLive.schema, 'qnoid-permanode-live-v1')
assert(Number.isSafeInteger(realLive.additionalLiveTransactionSummaries))
assert(realLive.additionalLiveTransactionSummaries >= 0)
assert(Date.parse(realLive.observedUtc) >= Date.parse(permanode.publishedUtc))
assert(Math.abs(Date.now() - Date.parse(realLive.observedUtc)) < 30000)
assert.equal(realLive.recordingIntervalSeconds, 5)
assert.equal(realLive.historicalEndHeight, permanode.original.end)
const historicalTransactions = permanode.earlier.transactionSummaries + permanode.original.transactionSummaries
const historicalCaptured = permanode.earlier.captured + permanode.original.captured
const partial = permanode.earlier.partial + permanode.original.partial
const format = n => n.toLocaleString('en-GB')
console.log('REAL HTTPS FEED: PASS', JSON.stringify({
  height: realLive.latestRecordedHeight,
  historicalTransactions, liveTransactions: realLive.additionalLiveTransactionSummaries,
  combined: historicalTransactions + realLive.additionalLiveTransactionSummaries
}))

const profile = mkdtempSync(join(tmpdir(), 'qnoid-dashboard-test-'))
let server, chrome
const sockets = []
async function connect(url) {
  const ws = new WebSocket(url)
  sockets.push(ws)
  await new Promise((ok, fail) => {
    ws.addEventListener('open', ok, { once: true })
    ws.addEventListener('error', fail, { once: true })
  })
  let id = 0
  const pending = new Map()
  const listeners = new Map()
  ws.addEventListener('message', e => {
    const m = JSON.parse(e.data)
    if (m.id) {
      const p = pending.get(m.id)
      if (!p) return
      pending.delete(m.id)
      clearTimeout(p.timer)
      if (m.error) p.reject(new Error(JSON.stringify(m.error)))
      else p.resolve(m.result)
    } else if (m.method) {
      const cb = listeners.get(m.method)
      if (cb) Promise.resolve(cb(m.params)).catch(error => console.error('CDP event:', error.message))
    }
  })
  return {
    on(method, handler) { listeners.set(method, handler) },
    send(method, params = {}) {
      return new Promise((resolve, reject) => {
        const next = ++id
        const timer = setTimeout(() => {
          pending.delete(next)
          reject(new Error('CDP timeout: ' + method))
        }, 15000)
        pending.set(next, { resolve, reject, timer })
        ws.send(JSON.stringify({ id: next, method, params }))
      })
    },
    close() { ws.close() }
  }
}

try {
  server = await preview({ preview: { host: '127.0.0.1', port: 0, strictPort: true } })
  const base = 'http://127.0.0.1:' + server.httpServer.address().port
  chrome = spawn(executable, [
    '--headless=new', '--remote-debugging-port=0',
    '--user-data-dir=' + profile, '--no-first-run',
    '--no-default-browser-check', '--disable-background-networking',
    '--disable-gpu', 'about:blank'
  ], { stdio: 'ignore', windowsHide: true })
  chrome.on('error', e => console.error('Browser launch:', e.message))
  const portPath = join(profile, 'DevToolsActivePort')
  await until(() => existsSync(portPath), 'browser debugging port')
  const port = readFileSync(portPath, 'utf8').split(/\r?\n/)[0]
  const debug = 'http://127.0.0.1:' + port

  for (const [name, width, height, mobile] of [
    ['DESKTOP', 1440, 1000, false],
    ['MOBILE', 390, 844, true]
  ]) {
    let live = structuredClone(realLive)
    live.observedUtc = new Date().toISOString()
    const target = await (await fetch(debug + '/json/new?about:blank', { method: 'PUT' })).json()
    const cdp = await connect(target.webSocketDebuggerUrl)
    await cdp.send('Page.enable')
    await cdp.send('Runtime.enable')
    await cdp.send('Emulation.setDeviceMetricsOverride', {
      width, height, deviceScaleFactor: 1, mobile
    })
    await cdp.send('Emulation.setEmulatedMedia', {
      features: [{ name: 'prefers-reduced-motion', value: 'no-preference' }]
    })
    cdp.on('Fetch.requestPaused', async ({ requestId, request }) => {
      const path = new URL(request.url).pathname
      const data = path === '/live.json' ? live
        : path === '/permanode/status.json' ? permanode
        : path === '/trace/status.json' ? trace : null
      if (!data) {
        await cdp.send('Fetch.continueRequest', { requestId })
        return
      }
      await cdp.send('Fetch.fulfillRequest', {
        requestId, responseCode: 200,
        responseHeaders: [
          { name: 'Content-Type', value: 'application/json' },
          { name: 'Access-Control-Allow-Origin', value: '*' },
          { name: 'Cache-Control', value: 'no-store' }
        ],
        body: Buffer.from(JSON.stringify(data)).toString('base64')
      })
    })
    await cdp.send('Fetch.enable', { patterns: [{ urlPattern: endpoint + '/*' }] })
    async function evaluate(expression) {
      const r = await cdp.send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true })
      if (r.exceptionDetails) throw new Error(r.exceptionDetails.text)
      return r.result?.value
    }
    const read = () => evaluate(`(() => {
      const tiles = Array.from(document.querySelectorAll('.pn-metrics .pn-metric'));
      const timeline = document.querySelector('.pn-timeline-total');
      const active = el => !!el && el.getAnimations().some(a => a.playState === 'running');
      return {
        names: tiles.map(t => t.querySelector('span')?.textContent),
        values: tiles.map(t => t.querySelector('strong')?.textContent.trim()),
        subtitles: tiles.map(t => t.querySelector('small')?.textContent.trim() ?? null),
        pulse: tiles.map(t => active(t.querySelector('strong'))),
        timeline: timeline?.querySelector('strong')?.textContent.trim(),
        timelineLabel: timeline?.querySelector('span')?.textContent,
        timelinePulse: active(timeline?.querySelector('strong')),
        version: document.querySelector('.footer')?.textContent.includes('v1.0.9'),
        width: innerWidth, scrollWidth: document.documentElement.scrollWidth,
        badges: [...document.querySelectorAll('.cloud-live-indicator')].map(b => ({
          text: b.textContent.trim(), animation: getComputedStyle(b).animationName
        }))
      }
    })()`)
    await cdp.send('Page.navigate', { url: base + '/permanode/' })
    const initial = await until(async () => {
      const r = await read()
      return r.values[1] === format(historicalTransactions + live.additionalLiveTransactionSummaries) && r
    }, name + ' initial recorded count')
    assert.deepEqual(initial.names, ['Latest recorded block', 'Transaction summaries', 'Partial responses', 'Historical blocks captured'])
    assert.deepEqual(initial.values, [format(live.latestRecordedHeight), format(historicalTransactions + live.additionalLiveTransactionSummaries), format(partial), format(historicalCaptured)])
    assert.deepEqual(initial.subtitles, [null, 'Since block ' + format(permanode.earlier.start), null, null])
    assert.equal(initial.timeline, initial.values[0])
    assert.equal(initial.timelineLabel, 'Latest recorded block')
    assert(initial.version)
    assert(initial.scrollWidth <= width + 1)
    assert.equal(initial.width, width)
    assert.equal(initial.badges.filter(b => b.text === 'LIVE · CLOUD RECORDING' && b.animation === 'cloud-badge-pulse').length, 2)
    console.log(name + ' PERMANODE REAL DATA AND LAYOUT: PASS', JSON.stringify(initial))

    // Deterministic change in transaction summaries only. No real data writes.
    live = { ...live, observedUtc: new Date().toISOString(),
      additionalLiveTransactionSummaries: live.additionalLiveTransactionSummaries + 4 }
    await until(async () => {
      const r = await read()
      return r.values[1] === format(historicalTransactions + live.additionalLiveTransactionSummaries) && r.pulse[1] && !r.pulse[0] && !r.timelinePulse
    }, name + ' independent transaction animation')
    console.log(name + ' INDEPENDENT TRANSACTION ANIMATION: PASS')

    const newRanges = structuredClone(live.liveRanges)
    newRanges.at(-1)[1]++
    live = { ...live, observedUtc: new Date().toISOString(),
      latestRecordedHeight: live.latestRecordedHeight + 1,
      additionalLiveBlocks: live.additionalLiveBlocks + 1,
      additionalLiveTransactionSummaries: live.additionalLiveTransactionSummaries + 2,
      liveRanges: newRanges }
    await until(async () => {
      const r = await read()
      return r.values[0] === format(live.latestRecordedHeight) &&
        r.values[1] === format(historicalTransactions + live.additionalLiveTransactionSummaries) &&
        r.timeline === r.values[0] && r.pulse[0] && r.pulse[1] && r.timelinePulse
    }, name + ' block and transaction animation')
    console.log(name + ' BLOCK AND TRANSACTION ANIMATION: PASS')

    // Restore real public values before taking the visual evidence screenshot.
    live = { ...structuredClone(realLive), observedUtc: new Date().toISOString() }
    await until(async () => (await read()).values[0] === format(realLive.latestRecordedHeight), name + ' restore real values')
    await sleep(1300)
    const pnShot = await cdp.send('Page.captureScreenshot', { format: 'png' })
    writeFileSync(join(output, name + '_PERMANODE.png'), Buffer.from(pnShot.data, 'base64'))

    await cdp.send('Page.navigate', { url: base + '/parano1d/trace/' })
    const traceResult = await until(async () => {
      const result = await evaluate(`(() => {
        const coverage = [...document.querySelectorAll('p')].find(p => p.textContent.includes('verified body coverage'));
        const badge = document.querySelector('.cloud-live-indicator');
        return coverage ? {
          coverage: coverage.textContent.trim(),
          live: badge?.textContent.trim(),
          animation: getComputedStyle(badge).animationName,
          version: document.querySelector('.footer')?.textContent.includes('v1.0.9'),
          width: innerWidth, scrollWidth: document.documentElement.scrollWidth,
          analysisDisabled: document.querySelector('.trace-analysis-controls button')?.disabled
        } : null
      })()`)
      return result
    }, name + ' Trace coverage')
    assert.equal(traceResult.coverage, trace.archiveCoverage.bodyCoveragePercent.toFixed(4) + '% verified body coverage within the recovered range from block ' + format(trace.archiveCoverage.startHeight) + ' to ' + format(trace.archiveCoverage.endHeight) + '.')
    assert.equal(traceResult.live, 'LIVE · COLLECTION MONITORING')
    assert.equal(traceResult.animation, 'cloud-badge-pulse')
    assert(traceResult.version && traceResult.analysisDisabled)
    assert.equal(traceResult.width, width)
    assert(traceResult.scrollWidth <= width + 1)
    console.log(name + ' TRACE: PASS', JSON.stringify(traceResult))
    const traceShot = await cdp.send('Page.captureScreenshot', { format: 'png' })
    writeFileSync(join(output, name + '_TRACE.png'), Buffer.from(traceShot.data, 'base64'))
    cdp.close()
    await fetch(debug + '/json/close/' + target.id)
  }
  console.log('DESKTOP AND MOBILE LIVE DASHBOARD: PASS')
} finally {
  for (const ws of sockets) { try { ws.close() } catch {} }
  if (chrome) {
    chrome.kill()
    await sleep(500)
  }
  if (server) await new Promise(ok => server.httpServer.close(ok))
  try { rmSync(profile, { recursive: true, force: true, maxRetries: 3, retryDelay: 300 }) } catch {}
}
