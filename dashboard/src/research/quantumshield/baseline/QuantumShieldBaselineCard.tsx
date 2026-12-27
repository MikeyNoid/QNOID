import ResearchMethodLabel from '../../components/ResearchMethodLabel'
import publication from './publication.json'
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
          <span className="experiment-entry-status research-status-initial">
            <strong>
              <span aria-hidden="true">&#9719; </span>
              Initial research only
            </strong>
            <small>Further investigation required</small>
          </span>
        </div>

        <div className="experiment-entry-label">
          QUANTUMSHIELD / BASELINE V{publication.source_version}
        </div>

        <h3>{publication.title}</h3>
        <ResearchMethodLabel publicationId="quantumshield-comparative-baseline" />

        <p>
          Comparative investigation of Ethereum, Solana and
          Parano1d cryptographic architectures under quantum
          threat models.
        </p>

        <div className="experiment-entry-metrics">
          <div>
            <strong>{publication.networks.length}</strong>
            <span>Networks</span>
          </div>
          <div>
            <strong>4</strong>
            <span>Hypotheses</span>
          </div>
          <div>
            <strong>10</strong>
            <span>References</span>
          </div>
        </div>

        <div className="experiment-entry-footer">
          <span>Explore scientific publication</span>
          <span aria-hidden="true">&rarr;</span>
        </div>
      </button>
    </section>
  )
}