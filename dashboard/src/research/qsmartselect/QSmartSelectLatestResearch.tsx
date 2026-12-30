import './QSmartSelectLatestResearch.css'

const root = '/research/qsmartselect/v2.1.0/'
const repository = 'https://github.com/MikeyNoid/QNOID'
const research = repository + '/tree/main/research/qsmartselect/research_archive/2026-12-30'
const runs = [
  { name: 'Screen', original: 9.675, fractional: 21.875, gain: 12.2 },
  { name: 'Confirmation 1', original: 9.25, fractional: 21.375, gain: 12.125 },
  { name: 'Confirmation 2', original: 8.35, fractional: 18.225, gain: 9.875 },
]
const evidence = [
  { name: 'Replicated native synthesis hardware evidence', file: 'QNOID_11Q_Native_Synthesis_run-20261230T213140096497Z_20261230T213750662802Z.zip', hash: '1376e8c8a855268e43618545fab847bbba52657153e49bddde247ae178530b10' },
  { name: 'Six-workload compilation benchmark', file: 'QNOID_QSmartSelect_v21_Generic_Compilation_20261230T220113383447Z.zip', hash: '4b63c6e24822b94796cc0dc85599fe213a3565e4425f3cc56dc27d0175819d99' },
  { name: 'Independent native synthesis audit', file: 'QNOID_11Q_Native_Synthesis_Independent_Audit_v1.0.0.zip', hash: '78c06b06cb5ffdf6773347fd4837af0dfecae532d348285bf025bc063ad24afc' },
]
export default function QSmartSelectLatestResearch() {
  return <section className="panel qs-latest" aria-labelledby="qs-latest-title">
    <div className="qs-latest-heading">
      <div><div className="eyebrow">30 DECEMBER 2026 · RESEARCH CHECKPOINT</div>
        <h2 id="qs-latest-title">QSmartSelect v2.1.0</h2>
      </div>
      <span className="product-status">Installed research standard</span>
    </div>
    <p>Calibration-aware routing with conditional exact native CZ and fractional RZZ KAK synthesis. QuantumShield retains responsibility for the mathematical workload, validation and approved execution.</p>
    <h3>Replicated fractional synthesis improvement</h3>
    <p className="muted">IBM Fez · 11 logical qubits + 1 routing wire · matched medium-depth mirror; not an IBM automatic-layout comparison.</p>
    <div className="qs-latest-metrics">
      <div><strong>40,000</strong><span>Total measurements</span></div>
      <div><strong>9.09% → 20.49%</strong><span>Pooled matched joint return</span></div>
      <div><strong>+11.40 pp</strong><span>Absolute advantage</span></div>
      <div><strong>108 → 72</strong><span>Native mirror entanglers</span></div>
    </div>
    <div className="qs-latest-chart" role="img" aria-label="Matched joint return: screen 9.675 versus 21.875 percent; confirmation one 9.25 versus 21.375 percent; confirmation two 8.35 versus 18.225 percent.">
      <div className="qs-latest-legend"><span><i className="qs-control"/>Original translation</span><span><i className="qs-fractional"/>Fractional KAK</span></div>
      {runs.map(run => <div key={run.name} className="qs-latest-chart-row">
        <span>{run.name}</span>
        <div className="qs-latest-bars">
          <div><div className="qs-latest-bar-track"><i className="qs-control" style={{ width: (run.original / 25 * 100) + '%' }}/></div><span>{run.original.toFixed(2)}%</span></div>
          <div><div className="qs-latest-bar-track"><i className="qs-fractional" style={{ width: (run.fractional / 25 * 100) + '%' }}/></div><span>{run.fractional.toFixed(2)}%</span></div>
        </div>
        <strong>+{run.gain.toFixed(2)} pp</strong>
      </div>)}
    </div>
    <p className="muted">24,000 directly matched arm measurements. All three descriptive intervals excluded zero; routing-wire cleanliness declined slightly. No universal fidelity claim.</p>
    <h3>Subsequent research and admission decisions</h3>
    <div className="qs-latest-studies">
      <div><strong>6/6</strong><span>Generic workloads fully validated; no distinct v2.1 improvement.</span></div>
      <div><strong>110 / 62</strong><span>Native entangler counts retained on the two 11-qubit workloads after three-wire and pre-routing diagnostics.</span></div>
      <div><strong>No adoption</strong><span>Post-native/translational pilots and additional logical/routing optimisations did not meet admission criteria.</span></div>
    </div>
    <p className="notice">The standard remains v2.1.0. These subsequent results are research evidence, not a new software version or a new blockchain anchor. NFT 004 remains the separate F11 comparative publication.</p>
    <h3>Source, reports and evidence</h3>
    <div className="qs-latest-links">
      <a className="explore" href={repository + '/blob/main/docs/standards/QNOID_QSMARTSELECT_NATIVE_STANDARD_v2.1.0.md'} target="_blank" rel="noopener noreferrer">v2.1.0 technical standard →</a>
      <a className="explore" href={root + 'software/QNOID_QSmartSelect_Native_Standard_v2.1.0.zip'} download>v2.1.0 installation package →</a>
      <a className="explore" href={repository + '/blob/main/research/qsmartselect/research_archive/2026-12-30/RESEARCH_CHECKPOINT.md'} target="_blank" rel="noopener noreferrer">Complete research checkpoint →</a>
      <a className="explore" href={research} target="_blank" rel="noopener noreferrer">Original runners, reports and audits →</a>
      <a className="explore" href={root + 'EVIDENCE_INDEX.json'} download>Evidence index and archive fingerprints →</a>
    </div>
    {evidence.map(item => <details key={item.file} className="qs-latest-evidence">
      <summary>{item.name}</summary>
      <a className="explore" href={root + 'evidence/' + item.file} download>Download verified archive →</a>
      <p className="muted">SHA-256</p><code>{item.hash}</code>
    </details>)}
    <p className="muted">Original archives available here are byte-for-byte downloads. The evidence index identifies additional locally preserved archives whose raw ZIP files have not yet been transferred; those are not presented as independently verified public downloads.</p>
  </section>
}
