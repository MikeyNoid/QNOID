import QnoidIcon from '../../QnoidIcon'
import ResearchMethodLabel from '../components/ResearchMethodLabel'
import '../experiment012/Experiment012Card.css'
import report from './report.json'

export default function QSmartSelectComparativeCard({ heading, onOpen }: { heading: string; onOpen: () => void }) {
  return <section className="experiment-entry">
    <div className="section-heading"><div><div className="eyebrow">SCIENTIFIC RESEARCH</div><h2>{heading}</h2></div></div>
    <button type="button" className="experiment-entry-card" onClick={onOpen}>
      <div className="experiment-entry-top">
        <span className="experiment-entry-icon"><QnoidIcon name="smartselect" size={32}/></span>
        <span className="experiment-entry-status research-status-completed"><strong>✓ Comparative hardware study complete</strong></span>
      </div>
      <div className="experiment-entry-label">QSMARTSELECT / QUANTUMSHIELD · QS-HERON-053A–F</div>
      <h3>F11 Comparative Hardware Study</h3>
      <ResearchMethodLabel publicationId="qsmartselect-f11-comparative"/>
      <p>Real quantum hardware execution of the integrated optimisation workflow. Three comparisons of a calibration-selected implementation with an automatic-layout control on the same mathematical workload.</p>
      <div className="experiment-entry-metrics">
        <div><strong>{report.total_measurements.toLocaleString('en-GB')}</strong><span>Measurements</span></div>
        <div><strong>{report.pooled.joint_success.qsmartselect_percent.toFixed(2)}%</strong><span>QSmartSelect joint success</span></div>
        <div><strong>+{report.pooled.joint_success.difference_percentage_points.toFixed(2)} pp</strong><span>Joint success advantage</span></div>
      </div>
      <div className="experiment-entry-integrity">✓ Evidence integrity anchored · NFT 004 · Parano1d</div>
      <div className="experiment-entry-footer"><span>Explore scientific publication</span><span aria-hidden="true">&rarr;</span></div>
    </button>
  </section>
}
