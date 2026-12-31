import QnoidIcon from '../../QnoidIcon'
import ResearchMethodLabel from '../components/ResearchMethodLabel'
import data from './ownership.json'
import '../experiment012/Experiment012Card.css'
import './Parano1dResearch.css'

export default function OwnershipCard({ heading, onOpen }: { heading: string; onOpen: () => void }) {
  return <section className="experiment-entry ownership-entry">
    <div className="section-heading">
      <div><div className="eyebrow">PARANO1D BLOCKCHAIN RESEARCH</div><h2>{heading}</h2></div>
    </div>
    <button type="button" className="experiment-entry-card" onClick={onOpen}>
      <div className="experiment-entry-top">
        <span className="experiment-entry-icon"><QnoidIcon name="verification" size={32}/></span>
        <span className="experiment-entry-status research-status-completed">
          <strong>✓ Independent verification complete</strong><small>Published · 31 December 2026</small>
        </span>
      </div>
      <div className="experiment-entry-label">FORMAL VERIFICATION / QNOID-LEAN-001</div>
      <h3>{data.title}</h3>
      <ResearchMethodLabel method={{ kind:'formal-verification', label:'Machine-checked formal verification', backend:'Lean 4.37.1', description:'Classical proof-assistant research, independent source-level checks and synthetic fixture reconstruction. No quantum hardware execution.' }}/>
      <p>Independent reproduction of Parano1d’s published ownership-witness theorems, additional Lean checks, and source-pinned alignment with the production address calculation.</p>
      <div className="experiment-entry-metrics">
        <div><strong>17</strong><span>Named Lean theorems</span></div>
        <div><strong>13/13</strong><span>Production source fingerprints</span></div>
        <div><strong>198/198</strong><span>Round transition comparisons</span></div>
      </div>
      <div className="experiment-entry-integrity">✓ Original proofs accepted · Supporting mathematical checks passed</div>
      <div className="experiment-entry-footer"><span>Read scientific publication</span><span aria-hidden="true">→</span></div>
    </button>
  </section>
}
