import { createHash } from 'node:crypto'
import { mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { join, relative } from 'node:path'
import { fileURLToPath } from 'node:url'

const dist = fileURLToPath(new URL('../dist/', import.meta.url))
const entry = join(dist, 'index.html')
const releasePath = 'dashboard-release.json'
const snapshotPath = 'permanode/status.json'
const routes = [
  'research/experiment-012-r1-r5',
  'research/quantumshield/f11',
  'permanode',
  'research/quantumshield/comparative',
  'research/qsmartselect/f11-comparative',
  'research/qsmartselect/v2.1.0',
  'research',
  'parano1d',
  'parano1d/trace',
  'parano1d/requests',
  'research/parano1d/ownership-proofs',
]

// The build identity covers the whole published app, including static assets,
// not just the software version. Recorder data refreshes are independent.
function filesUnder(directory) {
  return readdirSync(directory, { withFileTypes: true }).flatMap(item => {
    const path = join(directory, item.name)
    return item.isDirectory() ? filesUnder(path) : [path]
  })
}
const hash = createHash('sha256')
hash.update(readFileSync(new URL(import.meta.url)))
for (const file of filesUnder(dist).sort()) {
  const path = relative(dist, file).replaceAll('\\', '/')
  if (path === releasePath || path === snapshotPath || path === 'trace/status.json') continue
  const bytes = readFileSync(file)
  hash.update(path + '\0' + bytes.length + '\0')
  hash.update(bytes)
}
const buildId = hash.digest('hex')
const version = JSON.parse(readFileSync(new URL('../package.json', import.meta.url), 'utf8')).version
const builtAt = new Date().toISOString()
const source = readFileSync(entry, 'utf8')
if (!source.includes('</head>')) throw new Error('Dashboard HTML head missing')
// A cached HTML document can refer to a retired hashed JavaScript asset.
// Recover even when React cannot start, without reloading in a tight loop.
const recovery = `<script>
(() => {
  if (location.protocol === 'file:') return;
  let checking = false;
  addEventListener('error', async (event) => {
    const script = event.target;
    if (checking || !(script instanceof HTMLScriptElement) || script.type !== 'module' || !script.src || new URL(script.src).origin !== location.origin) return;
    checking = true;
    const root = document.getElementById('root');
    if (root && !root.hasChildNodes()) root.textContent = 'Loading the latest dashboard release…';
    try {
      const response = await fetch('/dashboard-release.json?fresh=' + Date.now(), { cache: 'no-store' });
      if (!response.ok) throw new Error('Release unavailable');
      const latest = await response.json();
      const url = new URL(location.href);
      const tried = url.searchParams.get('qnoid-release') === latest.buildId && Date.now() - Number(url.searchParams.get('qnoid-release-attempt')) < 120000;
      if (latest.schema === 'qnoid-dashboard-release-v1' && /^[a-f0-9]{64}$/.test(latest.buildId) && latest.buildId !== '${buildId}' && Date.parse(latest.builtAt) >= Date.parse('${builtAt}') && !tried) {
        url.searchParams.set('qnoid-release', latest.buildId);
        url.searchParams.set('qnoid-release-attempt', String(Date.now()));
        history.replaceState(history.state, '', url);
        location.reload();
        return;
      }
    } catch {}
    if (root) root.textContent = 'The dashboard could not load. Please refresh the page to try again.';
  }, true);
})();
</script>`
const html = source.replace('<head>', '<head>\n    ' + recovery).replace('</head>', `  <meta name="qnoid-build" content="${buildId}" />\n    <meta name="qnoid-built-at" content="${builtAt}" />\n  </head>`)
writeFileSync(entry, html)
writeFileSync(join(dist, releasePath), JSON.stringify({ schema: 'qnoid-dashboard-release-v1', buildId, version, builtAt }, null, 2) + '\n')

for (const route of routes) {
  const directory = join(dist, route)
  mkdirSync(directory, { recursive: true })
  const destination = join(directory, 'index.html')
  writeFileSync(destination, html)
  if (readFileSync(destination, 'utf8') !== html) throw new Error('Dashboard route mismatch: ' + route)
  console.log('Permanent dashboard route created: ' + route)
}
console.log(`Dashboard v${version} release identity: ${buildId}; ${routes.length + 1} entry points match.`)
