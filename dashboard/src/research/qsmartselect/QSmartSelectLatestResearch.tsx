import { useState } from 'react'
import { DualLayerSection, ScientificPanel, ScientificMetrics, EvidenceFingerprint, ScientificTerm } from '../components/ScientificPublication'
import PublicationNavigation from '../components/PublicationNavigation'
import CopyableFingerprint from '../components/CopyableFingerprint'
import { LatestHardwareLabel } from './QSmartSelectLatestCard'
import data from './latest-research-files.json'
import '../experiment012/Experiment012Evidence.css'
import './QSmartSelectComparative.css'
import './QSmartSelectLatestResearch.css'

const root = '/research/qsmartselect/v2.1.0/'
const repository = 'https://github.com/MikeyNoid/QNOID'
const archivePath = 'research/qsmartselect/research_archive/2026-12-30'
const research = repository + '/tree/main/' + archivePath
const sections = [
  { id: 'objective', title: '01 — Scientific objective' },
  { id: 'methodology', title: '02 — Experimental methodology' },
  { id: 'results', title: '03 — Experimental results' },
  { id: 'interactive-analysis', title: 'Interactive experimental analysis' },
  { id: 'statistical-analysis', title: '04 — Statistical analysis' },
  { id: 'subsequent-research', title: 'Subsequent research and admission decisions' },
  { id: 'limitations', title: '05 — Methodological limitations' },
  { id: 'conclusion', title: '06 — Scientific conclusion' },
  { id: 'verification', title: '07 — Evidence and verification' },
  { id: 'evidence', title: 'Scientific evidence and downloads' },
  { id: 'terminology', title: 'Scientific terminology' },
]
const runs = [
  { name: 'Pooled matched arms', original: 1091/120, fractional: 2459/120, gain: 11.4, perArm: 12000, job: '', interval: '' },
  { name: 'Screen', original: 9.675, fractional: 21.875, gain: 12.2, perArm: 4000, job: 'dcqngim0csbc73fij0a0', interval: '10.397 to 14.001 pp' },
  { name: 'Confirmation 1', original: 9.25, fractional: 21.375, gain: 12.125, perArm: 4000, job: 'dcqni70q40ec73fugp6g', interval: '10.568 to 13.681 pp' },
  { name: 'Confirmation 2', original: 8.35, fractional: 18.225, gain: 9.875, perArm: 4000, job: 'dcqnisoq40ec73fugqmg', interval: '8.404 to 11.349 pp' },
]
const fmt = (n:number) => n.toLocaleString('en-GB')
const pct = (n:number) => n.toFixed(2)+'%'
const anchor = (id: string) => ({ id, className: 'publication-section-anchor', tabIndex: -1 })
const evidenceStatus = {
  complete_archive: 'Complete archive available on GitHub',
  archive_verified_summary_only: 'Original archive fingerprint checked; summary files published',
  owner_reported_archive_not_transferred: 'Owner-reported archive fingerprint; raw archive not transferred',
}
function Bars({ run }: { run: typeof runs[number] }) {
  return <div className="qs-bars">
    <strong>{run.name} · {fmt(run.perArm)} measurements per arm</strong>
    <div className="qs-bar-line"><span>Original</span><div className="qs-track"><div className="qs-bar control" style={{width:run.original+'%'}}/></div><b>{pct(run.original)}</b></div>
    <div className="qs-bar-line"><span>Fractional KAK</span><div className="qs-track"><div className="qs-bar selected" style={{width:run.fractional+'%'}}/></div><b>{pct(run.fractional)}</b></div>
    <span className="qs-muted">+{run.gain.toFixed(3)} percentage points</span>
  </div>
}
function DownloadFile({ file }: { file: typeof data.files[number] }) {
  return <div className="experiment-evidence-block">
    <a className="experiment-evidence-download" href={root+file.path} download={file.name}>
      <div><strong>{file.title}</strong><span>{file.name}</span><span>{file.name.split('.').at(-1)?.toUpperCase()} | {(file.bytes/1024).toFixed(1)} KiB</span></div>
      <span className="evidence-download-label">{file.name.endsWith('.zip') ? 'Download ZIP' : 'Download'}</span>
    </a>
    <EvidenceFingerprint label={`${file.title} — SHA-256 fingerprint`} sha256={file.sha256}/>
  </div>
}
export default function QSmartSelectLatestResearch() {
  const [runIndex, setRunIndex] = useState(0)
  const run = runs[runIndex]
  return <article className="science-publication qs-publication qs-latest-publication" id="publication-top" tabIndex={-1}>
    <header className="science-publication-header">
      <div className="science-eyebrow">QSMARTSELECT / NATIVE SYNTHESIS · RESEARCH CHECKPOINT</div>
      <h1>QSmartSelect v2.1.0</h1>
      <p>Replicated fractional KAK synthesis improvement, with conditional adoption in the calibration-aware routing standard. Real IBM Quantum hardware, supported by mathematical validation and a documented record of subsequent research.</p>
      <div className="science-tags"><span>Research standard v2.1.0</span><span>IBM Fez · Heron</span><span>30 December 2026</span></div>
    </header>
    <LatestHardwareLabel />
    <div className="qnoid-package-fingerprint">
      <h2>Scientific evidence package fingerprint</h2>
      <p>Replicated 11-qubit native synthesis hardware study · preserved evidence archive · not NFT-anchored.</p>
      <CopyableFingerprint value={data.files[0].sha256}/>
      <a className="explore" href={root+data.files[0].path} download={data.files[0].name}>Download complete hardware evidence package →</a>
    </div>
    <PublicationNavigation sections={sections}/>
    <ScientificMetrics metrics={[
      {value:'40,000',label:'Total physical measurements'},
      {value:'9.09% → 20.49%',label:'Pooled matched joint return'},
      {value:'+11.40 pp',label:'Observed absolute advantage'},
      {value:'108 → 72',label:'Native mirror entanglers'},
    ]}/>
    <div {...anchor('objective')}><DualLayerSection title="01 — Scientific objective"
      scientific={<p>Investigate whether exact two-qubit KAK decomposition using fractional native rotations improves measured joint return for a fixed medium-depth generic mirror workload, while preserving its ideal operation and physical mapping. Assess the suitability of the technique for conditional admission to QSmartSelect.</p>}
      accessible={<p>Can we make a quantum circuit run more accurately by changing how its gates are built, without changing the calculation it performs or the physical qubits it uses? We tested this on a real IBM quantum computer and checked whether the improvement repeated.</p>}/></div>
    <div {...anchor('methodology')}><DualLayerSection title="02 — Experimental methodology"
      scientific={<><p>IBM Fez (Heron), 11 logical qubits plus one routing wire. The complete medium-depth forward/inverse mirror used a fixed physical map, with ideal identity validation. The screen compared the original, CZ KAK, fractional KAK and SPAM reference (16,000 measurements); two further jobs compared the original and fractional candidates with a reference (12,000 each).</p><p>QuantumShield defines the workload and manages approved execution; QSmartSelect performs equivalent native synthesis and selection. The mirror's native entangler count fell from 108 to 72 and depth from 328 to 314.</p></>}
      accessible={<><p>We ran the same quantum workload forwards and backwards. Ideally it should return to where it started. The original and optimised versions used the same physical qubits, so we could compare the effect of changing the gates rather than moving the circuit.</p><p>We ran an initial test followed by two confirmation jobs. Reference measurements helped distinguish preparation and readout errors from circuit errors.</p></>}/></div>
    <div {...anchor('results')}><DualLayerSection title="03 — Experimental results"
      scientific={<><p>Across 24,000 directly matched measurements, the original translation returned correctly in 1,091/12,000 shots (9.092%), while fractional KAK achieved 2,459/12,000 (20.492%): +11.400 percentage points. The three separate contrasts were +12.200, +12.125 and +9.875 pp. CZ KAK achieved 12.85% in the screen only.</p><p>The full campaign comprises 40,000 measurements, including reference and CZ-only screening arms.</p></>}
      accessible={<p>The optimised circuit returned the complete expected result more than twice as often: about 20 out of 100 attempts rather than 9. We saw an advantage in all three hardware jobs, although many measurements still contained errors.</p>}/></div>
    <div {...anchor('interactive-analysis')}><ScientificPanel title="Interactive experimental analysis">
      <div className="qs-controls"><label>Comparison<select aria-label="Select hardware comparison" value={runIndex} onChange={e=>setRunIndex(Number(e.target.value))}>{runs.map((r,i)=><option key={r.name} value={i}>{r.name}</option>)}</select></label></div>
      <Bars run={run}/>
      <div className="qs-summary"><strong>+{run.gain.toFixed(3)} percentage points</strong><span>{fmt(Math.round(run.fractional*run.perArm/100))} versus {fmt(Math.round(run.original*run.perArm/100))} successful joint returns.</span></div>
      <h3>All three physical hardware comparisons</h3>
      <div className="qs-comparison-grid">{runs.slice(1).map(r=><Bars key={r.name} run={r}/>)}</div>
      <p className="qs-muted">All bars use the same 0–100% scale. Joint return is the measured correct return of logical bits and the routing wire, not quantum process fidelity.</p>
      <details className="science-term"><summary>IBM Quantum job provenance and descriptive intervals</summary>{runs.slice(1).map(r=><div className="qs-member" key={r.job}><strong>{r.name}</strong><p>IBM job ID</p><CopyableFingerprint value={r.job}/><p>95% descriptive interval: {r.interval}</p></div>)}</details>
    </ScientificPanel></div>
    <div {...anchor('statistical-analysis')}><DualLayerSection title="04 — Statistical analysis"
      scientific={<><p>Each fractional KAK contrast passed the prespecified ≥5 pp effect threshold, with positive descriptive confidence intervals: +10.397 to +14.001 pp (screen), +10.568 to +13.681 pp (confirmation 1), and +8.404 to +11.349 pp (confirmation 2).</p><p>Pooled routing-wire zero declined from 94.017% to 92.625%. The gain was not uniform across endpoints. The intervals are descriptive shot-level comparisons, not a general hardware-population inference.</p></>}
      accessible={<p>The improvement was large enough to meet our predefined test threshold three times, but not every measurement improved. Repeating the experiments makes the result more convincing for this workload; it does not guarantee the same result on other quantum circuits or devices.</p>}/></div>
    <div {...anchor('subsequent-research')}><DualLayerSection title="Subsequent research and admission decisions"
      scientific={<><p>Six generic workloads at 2, 5, 7 and 11 logical qubits were fully validated, but produced no distinct v2.1 improvement. Post-native and translation-stage pilots did not meet the 5 pp hardware admission threshold. Further commuting-block, three-wire and pre-routing logical optimisation retained incumbent native counts of 110 and 62 on the two 11-qubit workloads; no lower-count candidate passed admission.</p><p>The full checkpoint retains earlier F11 90,750-shot comparisons, VF2/SABRE diagnostics, SWAP exposure studies and every subsequent negative result.</p></>}
      accessible={<p>We tested several other ways to improve the circuits. Some looked better on paper, but did not do better on IBM hardware; others did not reduce the final native gate count. We kept those results instead of quietly discarding them, and did not change the proven software standard.</p>}/></div>
    <div {...anchor('limitations')}><DualLayerSection title="05 — Methodological limitations"
      scientific={<p>The replicated finding is restricted to this generic medium-depth mirror on IBM Fez and its matched map. It is not a comparison against IBM automatic layout or a claim about arithmetic accuracy or universal fidelity. The deployed v2.1 adapter is not identical to the original research runner; eligibility and results depend on the workload and calibration. The strict compile admission rule retains the incumbent when an alternative fails validation or resource criteria.</p>}
      accessible={<p>We have found an improvement for one particular type of circuit, not a guarantee that every circuit will improve. The software uses the new technique only when it passes the required checks, and keeps the previous implementation otherwise.</p>}/></div>
    <div {...anchor('conclusion')}><DualLayerSection title="06 — Scientific conclusion"
      scientific={<p>Fractional native synthesis produced a replicated notable gain on the fixed medium mirror. QSmartSelect Routing v2.1.0 retains bounded v2.0 routing and conditionally applies exact CZ/fractional RZZ KAK synthesis. No later candidate qualified for adoption. Installation reported 23/23 policy and SDK tests passing. No new hardware execution or blockchain anchor is claimed by this publication.</p>}
      accessible={<p>QSmartSelect now includes the new technique as a carefully controlled option. We will keep researching improvements, but only adopt them when evidence supports the change. The current version remains v2.1.0.</p>}/></div>
    <div {...anchor('verification')}><DualLayerSection title="07 — Evidence and verification"
      scientific={<p>Published archives and documents carry byte-level SHA-256 fingerprints. The evidence index identifies eight complete original archives, three verified archives represented by selected reports, and ten owner-reported archives whose ZIP bytes have not yet been transferred. This checkpoint has not been anchored on Parano1d; NFT 004 belongs to the separate F11 study. Fingerprint agreement verifies file integrity, not scientific correctness.</p>}
      accessible={<p>Download the evidence and copy its unique digital fingerprint to compare it against your downloaded file. The published index distinguishes what is available now from what remains on the research machine. We have not created another evidence NFT for this study.</p>}/></div>
    <div {...anchor('evidence')}><ScientificPanel title="Scientific evidence and downloads">
      <div className="experiment-evidence">
        <p className="experiment-evidence-intro">Download the original published ZIPs, full research file, installation packages and checksum manifest. Each download includes a copyable SHA-256 fingerprint calculated from its exact bytes.</p>
        {data.files.map(file=><DownloadFile key={file.path} file={file}/>)}
        <div className="qs-latest-links"><a className="explore" href={repository+'/blob/main/docs/standards/QNOID_QSMARTSELECT_NATIVE_STANDARD_v2.1.0.md'} target="_blank" rel="noopener noreferrer">View v2.1.0 technical standard on GitHub →</a><a className="explore" href={research} target="_blank" rel="noopener noreferrer">Browse original research runners, reports and audits →</a></div>
        <details className="science-term"><summary>Additional archived research and fingerprints ({data.additional.length})</summary>{data.additional.map(item=><div className="qs-member" key={item.name}><strong>{item.title ?? item.name}</strong><p>{evidenceStatus[item.status as keyof typeof evidenceStatus]}</p>{item.repository_path && <a className="experiment-evidence-download" href={repository+'/blob/main/'+item.repository_path} target="_blank" rel="noopener noreferrer"><div><strong>Original evidence ZIP on GitHub</strong><span>{item.name}</span></div><span className="evidence-download-label">View / download</span></a>}{item.summary_files && <a className="explore" href={research+'/archive_summaries/'+item.name.replace(/\.zip$/,'')} target="_blank" rel="noopener noreferrer">Browse published summaries →</a>}<EvidenceFingerprint label="Recorded archive SHA-256 fingerprint" sha256={item.sha256}/></div>)}</details>
      </div>
    </ScientificPanel></div>
    <div {...anchor('terminology')}><ScientificPanel title="Scientific terminology">
      <ScientificTerm term="KAK synthesis" definition="A decomposition of a two-qubit unitary into single-qubit operations and a canonical entangling interaction, enabling alternative exact native implementations."/>
      <ScientificTerm term="Fractional RZZ" definition="A native two-qubit ZZ rotation with an adjustable angle, where supported by the hardware target."/>
      <ScientificTerm term="Mirror circuit" definition="A circuit followed by its inverse, used to test how often the complete operation returns to the expected state."/>
      <ScientificTerm term="Joint return" definition="The fraction of measured shots in which every required logical and routing bit returns correctly."/>
      <ScientificTerm term="SPAM" definition="State preparation and measurement errors, estimated separately using reference circuits."/>
      <ScientificTerm term="SHA-256" definition="A cryptographic fingerprint of a file's exact bytes, used to check whether the downloaded bytes match the preserved reference."/>
    </ScientificPanel></div>
  </article>
}
