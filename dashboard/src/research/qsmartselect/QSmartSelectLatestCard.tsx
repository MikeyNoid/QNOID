import QnoidIcon from '../../QnoidIcon'
import ResearchMethodLabel from '../components/ResearchMethodLabel'
import '../experiment012/Experiment012Card.css'
import './QSmartSelectLatestResearch.css'

export function LatestHardwareLabel() {
  return <ResearchMethodLabel method={{ kind: 'physical-hardware', label: 'Real IBM Quantum Hardware', backend: 'Heron · ibm_fez', description: 'Three recorded IBM Fez hardware jobs: screening and two independent confirmation jobs.' }}/>
}

export default function QSmartSelectLatestCard({ heading, onOpen }: { heading: string; onOpen: () => void }) {
  return <section className="experiment-entry">
    <div className="section-heading"><div><div className="eyebrow">SCIENTIFIC RESEARCH</div><h2>{heading}</h2></div></div>
    <button type="button" className="experiment-entry-card qs-latest-entry" onClick={onOpen}>
      <div className="experiment-entry-top">
        <span className="experiment-entry-icon"><QnoidIcon name="smartselect" size={32}/></span>
        <span className="experiment-entry-status research-status-completed"><strong>✓ Hardware improvement replicated</strong><small>Research standard v2.1.0</small></span>
      </div>
      <div className="experiment-entry-label">QSMARTSELECT · NATIVE SYNTHESIS · 30 DECEMBER 2026</div>
      <h3>QSmartSelect v2.1.0</h3>
      <LatestHardwareLabel />
      <p>Calibration-aware routing and conditional native gate synthesis. Three real IBM Quantum hardware jobs compared the original translation with fractional KAK synthesis on the same 11-qubit workload and physical map.</p>
      <div className="experiment-entry-metrics">
        <div><strong>40,000</strong><span>Physical measurements</span></div>
        <div><strong>9.09% → 20.49%</strong><span>Matched joint return</span></div>
        <div><strong>+11.40 pp</strong><span>Joint return advantage</span></div>
      </div>
      <div className="experiment-entry-integrity qs-latest-unanchored">✓ Preserved research evidence · SHA-256 fingerprints · Not NFT-anchored</div>
      <div className="experiment-entry-footer"><span>Explore scientific publication</span><span aria-hidden="true">&rarr;</span></div>
    </button>
  </section>
}
