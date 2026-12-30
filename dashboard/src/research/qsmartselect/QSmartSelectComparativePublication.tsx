import { useState } from 'react'
import { DualLayerSection, ScientificPanel, ScientificMetrics, EvidenceFingerprint } from '../components/ScientificPublication'
import ResearchMethodLabel from '../components/ResearchMethodLabel'
import EvidencePackageDownload from '../components/EvidencePackageDownload'
import PackageFingerprint from '../components/PackageFingerprint'
import QSmartSelectAnchor from './QSmartSelectAnchor'
import packages from '../components/evidence-packages.json'
import report from './report.json'
import aliases from './aliases.json'
import './QSmartSelectComparative.css'

const id = 'qsmartselect-f11-comparative'
const evidence = packages.find(p => p.publication_id === id)!
const metrics = {
  joint_success: 'Joint success',
  arithmetic_success: 'Correct arithmetic',
  workspace_zero: 'Workspace measured zero',
} as const
type Metric = keyof typeof metrics
const fmt = (n: number) => n.toLocaleString('en-GB')
const pct = (n: number) => n.toFixed(2) + '%'
const definitions: Record<Metric, string> = {
  joint_success: 'Correct arithmetic output and both workspace bits measured zero in the same shot.',
  arithmetic_success: 'Correct four-bit result, regardless of workspace measurement.',
  workspace_zero: 'Both workspace bits measured zero, regardless of arithmetic output.',
}

function Bars({ label, selected, control }: { label: string; selected: number; control: number }) {
  return <div className="qs-bars">
    <strong>{label}</strong>
    <div className="qs-bar-line"><span>QSmartSelect</span><div className="qs-track"><div className="qs-bar selected" style={{width: selected + '%'}}/></div><b>{pct(selected)}</b></div>
    <div className="qs-bar-line"><span>Automatic</span><div className="qs-track"><div className="qs-bar control" style={{width: control + '%'}}/></div><b>{pct(control)}</b></div>
  </div>
}
export default function QSmartSelectComparativePublication({onVerify}: {onVerify: () => void}) {
  const [metric, setMetric] = useState<Metric>('joint_success')
  const [run, setRun] = useState('pooled')
  // The per-input pooled values are calculated directly from per-run counts independent of the report's pooled-row label.
  const inputData = Array.from({length: 11}, (_, input) => {
    const subset = report.input_results.filter(row => typeof row.run === 'number' && row.input === input && (run === 'pooled' || String(row.run) === run))
    function rate(arm: string) {
      const r = subset.filter(row => row.arm === arm)
      return 100 * r.reduce((sum,row) => sum + row[metric],0) / r.reduce((sum,row) => sum + row.shots,0)
    }
    return {input, selected: rate('qsmartselect'), control: rate('default')}
  })
  const selectedRun = report.runs.find(r => String(r.run) === run)
  const result = selectedRun ? selectedRun.metrics[metric] : report.pooled[metric]
  const n = selectedRun?.measurements_per_arm ?? report.measurements_per_arm
  const joint = report.pooled.joint_success
  return <article className="science-publication qs-publication">
    <header className="science-publication-header">
      <div className="science-eyebrow">QSMARTSELECT / QUANTUMSHIELD · QS-HERON-053A–053F</div>
      <h1>F11 Comparative Hardware Study</h1>
      <p>Calibration-aware quantum hardware optimisation with mathematical validation and physical execution on IBM Heron. Three comparisons using the same fixed compiled implementations.</p>
      <ResearchMethodLabel publicationId={id}/>
      <div className="science-tags"><span>Hardware study complete</span><span>30 December 2026</span><span>F11 modular doubling</span></div>
    </header>
    <PackageFingerprint publicationId={id}/>
    <ScientificMetrics metrics={[
      {value: fmt(report.total_measurements), label:'Total physical measurements'},
      {value: pct(joint.qsmartselect_percent), label:'QSmartSelect joint success'},
      {value: pct(joint.default_percent), label:'Automatic-layout joint success'},
      {value: '+' + joint.difference_percentage_points.toFixed(2) + ' pp', label:'Observed advantage in joint success'},
    ]}/>
    <DualLayerSection title="Objective" scientific={<p>Evaluate the integrated QuantumShield–QSmartSelect workflow using reversible modular doubling over F11: x → 2x mod 11, for all 11 field inputs. Compare two mathematically validated physical implementations using correct arithmetic and zero measured workspace as the primary joint endpoint.</p>} accessible={<p>Can choosing better physical qubits and a better circuit implementation help a real quantum computer get the same maths problem right more often? Both implementations solve the same reduced-scale problem; only the hardware implementation differs.</p>}/>
    <ScientificPanel title="Integrated research workflow">
      <div className="qs-workflow">
        <div><strong>1. QuantumShield</strong><h3>Mathematical problem definition</h3><p>Constructs the six-logical-qubit modular doubling circuit and specifies the mathematical requirements.</p></div>
        <span aria-hidden="true">↓</span>
        <div className="qs-workflow-opt"><strong>2. QSmartSelect</strong><h3>Intelligent optimisation</h3><p>Evaluates live calibration, qubit connectivity and native compilation. Selects the best ranked mathematically validated candidate among six eligible layouts.</p></div>
        <span aria-hidden="true">↓</span>
        <div><strong>3. QuantumShield</strong><h3>Mathematical execution</h3><p>Validates the returned circuit and measurement mapping, preserves the compiled core without recompilation, and executes only following approval.</p></div>
      </div>
    </ScientificPanel>
    <ScientificPanel title="Interactive hardware results">
      <div className="qs-controls"><label>Success metric<select value={metric} onChange={e => setMetric(e.target.value as Metric)}>{Object.entries(metrics).map(([k,v])=><option key={k} value={k}>{v}</option>)}</select></label>
      <label>Comparison<select value={run} onChange={e=>setRun(e.target.value)}><option value="pooled">All comparisons · 176,000 shots</option>{report.runs.map(r=><option key={r.run} value={r.run}>Comparison {r.run} · {fmt(r.measurements_per_arm)} per arm</option>)}</select></label></div>
      <p className="qs-muted">{definitions[metric]} Each result uses {fmt(n)} measurements per arm.</p>
      <Bars label={metrics[metric]} selected={result.qsmartselect_percent} control={result.default_percent}/>
      <div className="qs-summary"><strong>+{result.difference_percentage_points.toFixed(2)} percentage points</strong><span>{fmt(result.qsmartselect_successes)} vs {fmt(result.default_successes)} successful measurements. {result.relative_improvement_percent.toFixed(2)}% relative observed improvement.</span></div>
      <h3>Results across all three comparisons</h3>
      <div className="qs-comparison-grid">{report.runs.map(r=><Bars key={r.run} label={fmt(r.measurements_per_arm)+' shots per arm'} selected={r.metrics[metric].qsmartselect_percent} control={r.metrics[metric].default_percent}/>)}</div>
      <details className="science-term" open><summary>Results by mathematical input</summary><p>For each input x, the expected output is 2x mod 11. Showing {run === 'pooled' ? 'all three comparisons pooled' : 'comparison '+run}.</p>
        <div className="qs-input-scroll"><table className="qs-table"><thead><tr><th>Input x</th><th>Expected</th><th>QSmartSelect</th><th>Automatic</th><th>Difference</th></tr></thead><tbody>{inputData.map(row=><tr key={row.input}><td>{row.input}</td><td>{2*row.input%11}</td><td><div className="qs-table-bar"><i style={{width:row.selected+'%'}}/><span>{pct(row.selected)}</span></div></td><td><div className="qs-table-bar control"><i style={{width:row.control+'%'}}/><span>{pct(row.control)}</span></div></td><td>{(row.selected-row.control).toFixed(2)} pp</td></tr>)}</tbody></table></div>
      </details>
      <p className="qs-muted">All bars use a common 0–100% scale. These are measured basis-state outcomes, not quantum process fidelity.</p>
    </ScientificPanel>
    <ScientificPanel title="Hardware and execution details">
      <div className="qs-hardware-grid">
      <div><ResearchMethodLabel publicationId={id}/><h3>IBM Heron · Fez</h3><p>Six logical qubits: four arithmetic bits, two workspace bits. All 11 field inputs tested in both arms.</p><p>QSmartSelect native entanglers: {report.qsmartselect_native_entanglers}; automatic-layout control: 273.</p></div>
      <div><h3>Physical qubit mapping</h3><p>QSmartSelect input: 108, 109, 110, 111, 112, 118</p><p>QSmartSelect output: 110, 108, 109, 118, 112, 111</p><p>Control input: 98, 110, 113, 112, 114, 111</p><p>Control output: 113, 112, 98, 111, 114, 110</p></div>
      </div>
      {report.runs.map(r=><details className="science-term" key={r.run}><summary>Comparison {r.run} — {fmt(r.measurements_per_arm)} per arm ({fmt(r.total_measurements)} total)</summary><p>{r.shots_per_input.toLocaleString('en-GB')} shots per input per implementation. {r.run===1?'Two sequential jobs.':'One paired job with alternating arm order.'}</p><div className="qs-input-scroll"><table className="qs-table"><thead><tr><th>Metric</th><th>QSmartSelect</th><th>Automatic</th><th>Difference</th></tr></thead><tbody>{(Object.keys(metrics) as Metric[]).map(k=><tr key={k}><td>{metrics[k]}</td><td>{fmt(r.metrics[k].qsmartselect_successes)} ({pct(r.metrics[k].qsmartselect_percent)})</td><td>{fmt(r.metrics[k].default_successes)} ({pct(r.metrics[k].default_percent)})</td><td>{r.metrics[k].difference_percentage_points.toFixed(2)} pp</td></tr>)}</tbody></table></div></details>)}
      <h3>IBM job provenance</h3>
      {report.hardware_jobs.map((job,i)=><details className="science-term" key={job.job_id}><summary>{['053C · Selected','053D · Control','053E · Paired 22,000 per arm','053F · Paired 55,000 per arm'][i]} — {job.job_id}</summary>
        {([['Execution plan',job.plan_sha256],['Submission intent',job.intent_sha256],['Job record',job.job_record_sha256],['Submitted QPY circuits',job.submission_qpy_sha256]]).map(([label,hash])=><EvidenceFingerprint key={label} label={label+' — SHA-256 fingerprint'} sha256={hash}/>)}
      </details>)}
    </ScientificPanel>
    <DualLayerSection title="Scientific conclusion" scientific={<p>Across the recorded 88,000 shots per arm, QSmartSelect achieved {fmt(joint.qsmartselect_successes)} joint successes versus {fmt(joint.default_successes)} for the automatic-layout control: +{joint.difference_percentage_points.toFixed(3)} percentage points, or {joint.relative_improvement_percent.toFixed(3)}% relative observed improvement. The advantage was observed in each comparison and supports this specific integrated hardware optimisation workflow.</p>} accessible={<p>The selected implementation produced {fmt(joint.qsmartselect_successes-joint.default_successes)} more completely correct outputs in the same number of attempts — more than twice as many. The improvement was observed in all three comparisons, though many outputs still contained errors.</p>}/>
    <DualLayerSection title="Limitations" scientific={<ul>{report.limitations.map(l=><li key={l}>{l}</li>)}</ul>} accessible={<p>We repeated the same two implementations on one quantum computer, not on three separately recalibrated devices. This shows a real improvement for this particular small arithmetic problem. It does not prove that QSmartSelect always wins, that quantum operations are error-free, or that a production blockchain can be broken.</p>}/>
    <EvidencePackageDownload publicationId={id} showAnchorStatus={false} showFingerprintDownload={false}/>
    <ScientificPanel title="Additional research file">
      <div className="experiment-evidence">
        <p>F11 modular addition (90,750 measurements) — a separate IBM Heron hardware comparison of the original adder and the fully validated in-place adder. Joint success: original IBM automatic 0.192%, in-place IBM automatic 0.493%, in-place QSmartSelect 0.245%. Absolute accuracy remained low. The original 176,000-measurement modular doubling evidence remains unchanged.</p>
        <a className="experiment-evidence-download" href="/evidence/packages/QNOID_F11_Native_Hardware_90750_results-20261230T175436496674Z.zip" download="QNOID_F11_Native_Hardware_90750_results-20261230T175436496674Z.zip">
          <div><strong>F11 modular addition — hardware evidence</strong><span>QNOID_F11_Native_Hardware_90750_results-20261230T175436496674Z.zip</span><span>ZIP | 3098.0 KiB</span></div>
          <span className="evidence-download-label">Download ZIP</span>
        </a>
        <EvidenceFingerprint label="Additional research ZIP — SHA-256 fingerprint" sha256="eec00097cc5b514a23fb2bd0693465bca6a1fafd00ec8e7fce844253adf3b566"/>
      </div>
    </ScientificPanel>
    <ScientificPanel title="Scientific evidence anchor"><QSmartSelectAnchor/></ScientificPanel>
    <ScientificPanel title="Evidence fingerprints and verification">
      <p className="qs-muted">Every fingerprint below can be copied into the existing dashboard verifier. The verifier checks the ZIP and its individual physical members against the registered SHA-256 values.</p>
      <button type="button" className="qnoid-copy-button" onClick={onVerify}>Open dashboard verification &rarr;</button>
      <EvidenceFingerprint label="Package manifest — SHA-256 fingerprint" sha256={evidence.manifest_sha256}/>
      <details className="science-term"><summary>Browse all {evidence.archive_members} archived files and SHA-256 fingerprints</summary>
        {evidence.verification_members.map(member=><div key={member.path} className="qs-member"><strong>{member.path}</strong><span className="qs-muted">{fmt(member.bytes)} bytes</span><EvidenceFingerprint label="SHA-256 fingerprint" sha256={member.sha256}/></div>)}
      </details>
      <details className="science-term"><summary>Deduplicated logical paths ({aliases.length} aliases)</summary><p>Identical evidence bytes are stored once. The package manifest maps every original logical path to the physical archive file, so all original evidence remains represented.</p>{aliases.map(a=><div className="qs-member" key={a.logical}><strong>{a.logical}</strong><p>Stored as: {a.archive}</p></div>)}</details>
    </ScientificPanel>
  </article>
}
