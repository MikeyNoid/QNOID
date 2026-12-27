import logo from './parano1d-logo.webp'
import QnoidIcon from './QnoidIcon'

type Props = {
  onExplore: () => void
}

const stages = [
  {
    title: 'IBM Quantum',
    subtitle: 'Hardware experiments',
    icon: 'compute',
  },
  {
    title: 'QNOID',
    subtitle: 'Scientific evidence',
    icon: 'lab',
  },
  {
    title: 'SHA-256',
    subtitle: 'Cryptographic fingerprints',
    icon: 'verification',
  },
  {
    title: 'Parano1d',
    subtitle: 'Blockchain anchoring',
    icon: 'parano1d',
  },
]

const capabilities = [
  {
    title: 'Quantum hardware',
    description: 'Real experimental measurements from IBM Quantum hardware.',
  },
  {
    title: 'Scientific verification',
    description: 'Independent analysis, methodology and reproducible results.',
  },
  {
    title: 'Cryptographic integrity',
    description: 'SHA-256 fingerprints identify changes to preserved evidence.',
  },
  {
    title: 'Blockchain anchoring',
    description: 'Tamper-evident records anchored on the Parano1d blockchain.',
  },
]

export default function EvidenceInfrastructure({
  onExplore,
}: Props) {
  return (
    <section
      className="evidence-infrastructure"
      aria-labelledby="evidence-heading"
    >
      <div className="evidence-header">
        <div>
          <div className="eyebrow">
            BLOCKCHAIN EVIDENCE INFRASTRUCTURE
          </div>

          <h2 id="evidence-heading">
            Scientific discovery.
            <span> Verifiable evidence.</span>
          </h2>

          <p>
            Connecting quantum computing research with
            tamper-evident records on the Parano1d blockchain.
          </p>
        </div>

        <div className="evidence-brand">
          <img src={logo} alt="" />
          <strong>Parano1d</strong>
          <small>Blockchain infrastructure</small>
        </div>
      </div>

      <div className="evidence-workflow-label">
        RESEARCH EVIDENCE WORKFLOW
      </div>

      <div className="evidence-workflow">
        {stages.map((stage, index) => (
          <div className="evidence-stage" key={stage.title}>
            <div className="evidence-stage-icon">
              {stage.icon === 'parano1d' ? (
                <img src={logo} alt="" />
              ) : (
                <QnoidIcon name={stage.icon} size={34} />
              )}
            </div>

            <strong>{stage.title}</strong>
            <small>{stage.subtitle}</small>

            {index < stages.length - 1 && (
              <div
                className="evidence-connector"
                aria-hidden="true"
                style={{ animationDelay: `${index * 0.8}s` }}
              />
            )}
          </div>
        ))}
      </div>

      <div className="evidence-capabilities">
        {capabilities.map(capability => (
          <div
            className="evidence-capability"
            key={capability.title}
          >
            <h3>{capability.title}</h3>
            <p>{capability.description}</p>
          </div>
        ))}
      </div>

      <div className="evidence-integrity-note">
        <QnoidIcon name="verification" size={26} />

        <div>
          <strong>Preserving scientific integrity</strong>
          <p>
            Blockchain anchoring supports evidence integrity
            and traceability. Scientific correctness requires
            independent analysis and validation.
          </p>
        </div>
      </div>

      <div className="evidence-actions">
        <button
          type="button"
          className="evidence-explore"
          onClick={onExplore}
        >
          Explore verification infrastructure &rarr;
        </button>

        <small>
          Illustrative workflow. Live dashboard services
          are not yet connected.
        </small>
      </div>
    </section>
  )
}