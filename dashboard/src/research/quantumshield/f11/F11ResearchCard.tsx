import ResearchMethodLabel from '../../components/ResearchMethodLabel'
import evidence from './evidence.json'
import QnoidIcon from '../../../QnoidIcon'
import '../../experiment012/Experiment012Card.css'

export default function F11ResearchCard({
  heading,
  onOpen,
}: {
  heading: string
  onOpen: () => void
}) {
  const completed = evidence.components.filter(
    (item) => item.reported_validation_status === 'PASS'
  ).length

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
              Mathematical validation complete
            </strong>
          </span>
        </div>

        <div className="experiment-entry-label">
          QUANTUMSHIELD / QS-HERON-052 V1.0.0
        </div>

        <h3>F11 Reversible Elliptic Curve Arithmetic</h3>
        <ResearchMethodLabel publicationId="quantumshield-f11" />

        <p>
          Reversible prime-field and elliptic curve
          mathematics, coherent fixed-generator arithmetic
          and comparative logical circuit resource analysis.
        </p>

        <div className="experiment-entry-metrics">
          <div>
            <strong>
              {completed}/{evidence.components.length}
            </strong>
            <span>Mathematical milestones</span>
          </div>
          <div>
            <strong>
              {evidence.field_modulus}
            </strong>
            <span>Field modulus</span>
          </div>
          <div>
            <strong>
              {evidence.historical_resource_comparisons.length}
            </strong>
            <span>Resource comparisons</span>
          </div>
        </div>

        <div className="experiment-entry-integrity">✓ Evidence integrity anchored · NFT 002 · Parano1d</div>

        <div className="experiment-entry-footer">
          <span>Explore scientific publication</span>
          <span aria-hidden="true">&rarr;</span>
        </div>
      </button>
    </section>
  )
}
