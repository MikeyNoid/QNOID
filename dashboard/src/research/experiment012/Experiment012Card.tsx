import ResearchMethodLabel from '../components/ResearchMethodLabel'
import publication from './publication.json'
import QnoidIcon from '../../QnoidIcon'
import './Experiment012Card.css'

export default function Experiment012Card({
  heading,
  onOpen,
}: {
  heading: string
  onOpen: () => void
}) {
  return (
    <section className="experiment-entry">
      <div className="section-heading">
        <div>
          <div className="eyebrow">SCIENTIFIC RESEARCH</div>
          <h2>{heading}</h2>
        </div>
      </div>

      <button
        type="button"
        className="experiment-entry-card"
        onClick={onOpen}
      >
        <div className="experiment-entry-top">
          <span className="experiment-entry-icon">
            <QnoidIcon name="lab" size={32} />
          </span>

          <span className="experiment-entry-status research-status-completed">
            <strong>
              <span aria-hidden="true">&#10003; </span>
              Completed research
            </strong>
            <small>Experimental results validated</small>
          </span>
        </div>

        <div className="experiment-entry-label">
          EXPERIMENT 012 / IBM FEZ
        </div>

        <h3>{publication.title}</h3>
        <ResearchMethodLabel publicationId="experiment-012-r1-r5" />

        <p>
          Five independent hardware replications investigating
          the relationship between physical qubit selection
          and quantum-state fidelity.
        </p>

        <div className="experiment-entry-metrics">
          <div>
            <strong>
              {publication.measurements.toLocaleString('en-GB')}
            </strong>
            <span>Measurements</span>
          </div>

          <div>
            <strong>{publication.circuits}</strong>
            <span>Quantum circuits</span>
          </div>

          <div>
            <strong>{publication.replications}</strong>
            <span>Replications</span>
          </div>
        </div>

        <div className="experiment-entry-integrity">✓ Evidence integrity anchored · NFT 001 · Parano1d</div>

        <div className="experiment-entry-footer">
          <span>Explore scientific publication</span>
          <span aria-hidden="true">&rarr;</span>
        </div>
      </button>
    </section>
  )
}