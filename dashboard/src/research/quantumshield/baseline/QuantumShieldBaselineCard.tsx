import ResearchMethodLabel from '../../components/ResearchMethodLabel'
import assessment from './assessment.json'
import QnoidIcon from '../../../QnoidIcon'
import '../../experiment012/Experiment012Card.css'

export default function QuantumShieldBaselineCard({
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
            <QnoidIcon name="shield" size={32} />
          </span>
          <span className="experiment-entry-status research-status-completed">
            <strong>
              <span aria-hidden="true">&#10003; </span>
              Comparative assessment complete
            </strong>
            <small>Conditional findings</small>
          </span>
        </div>

        <div className="experiment-entry-label">
          QUANTUMSHIELD / ASSESSMENT V{assessment.source_version}
        </div>

        <h3>{assessment.title}</h3>
        <ResearchMethodLabel publicationId={assessment.publication_id} />

        <p>
          Independent mathematical research into Ethereum, Solana and
          Parano1d ownership under future quantum threats, informed by
          previous QNOID research and IBM Heron experimental evidence.
        </p>

        <div className="experiment-entry-metrics">
          <div>
            <strong>{assessment.networks.length}</strong>
            <span>Networks</span>
          </div>
          <div>
            <strong>{assessment.archives}</strong>
            <span>Evidence archives</span>
          </div>
          <div>
            <strong>{assessment.release_files}</strong>
            <span>Research files</span>
          </div>
        </div>

        <div className="experiment-entry-integrity">✓ Evidence integrity anchored · NFT 003 · Parano1d</div>

        <div className="experiment-entry-footer">
          <span>Explore scientific publication</span>
          <span aria-hidden="true">&rarr;</span>
        </div>
      </button>
    </section>
  )
}