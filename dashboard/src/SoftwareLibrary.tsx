import QnoidIcon from './QnoidIcon'

const repository = 'https://github.com/MikeyNoid/QNOID'
const sourceCommit = 'e09be962a7d1ae778d3663d0f2d3bee8871b648f'

const softwareCatalogue = [
  {
    id: 'smartselect',
    title: 'SmartSelect',
    version: 'v0.4.0 research software',
    icon: 'smartselect',
    colour: '#F472B6',
    description: 'Calibration-aware quantum hardware selection, experimental planning and scientific evidence preservation.',
    source: `${repository}/blob/${sourceCommit}/smartselect_v040_cli.py`,
    research: '/research/experiment-012-r1-r5/',
    releaseStatus: 'Packaged release pending review',
  },
  {
    id: 'qsmartselect',
    title: 'QSmartSelect',
    version: 'v2.1.0 Heron-native research standard',
    icon: 'smartselect',
    colour: '#BBA5F5',
    description: 'Calibration-aware bounded routing with conditional exact CZ and fractional RZZ synthesis. The installed research standard retains validated incumbents when new candidates do not qualify.',
    source: `${repository}/tree/main/research/qsmartselect`,
    research: '/research/qsmartselect/v2.1.0/RESEARCH_CHECKPOINT.md',
    releaseStatus: 'Versioned research package available',
  },
  {
    id: 'quantumshield',
    title: 'QuantumShield',
    version: 'Reversible arithmetic research',
    icon: 'shield',
    colour: '#91C9B9',
    description: 'Reversible prime-field and elliptic curve arithmetic, mathematical validation and quantum algorithm research.',
    source: `${repository}/tree/${sourceCommit}/research/quantumshield/heron_math`,
    research: '/research/quantumshield/f11/',
    releaseStatus: 'Packaged release pending review',
  },
  {
    id: 'verification',
    title: 'QNOID Evidence Verifier',
    version: 'Original verification research software',
    icon: 'verification',
    colour: '#73FEC4',
    description: 'Cryptographic evidence integrity checks and tamper detection. Dedicated NFT evidence verification is planned for the next release.',
    source: `${repository}/blob/${sourceCommit}/qnoid_verify.py`,
    research: null,
    releaseStatus: 'Upgrade planned',
  },
]

export default function SoftwareLibrary() {
  return (
    <>
      <section className="hero">
        <div className="eyebrow">QNOID SOFTWARE DEVELOPMENT</div>
        <h1>Software Library</h1>

        <p>
          Explore the software developed through QNOID's quantum computing
          research and scientific evidence infrastructure.
        </p>

        <p>
          Published software sources are available for inspection.
          Downloadable release packages will include installation
          instructions, version information and SHA-256 fingerprints.
        </p>

        <div className="hero-tags">
          <span>{softwareCatalogue.length} software projects</span>
          <span>Scientific research software</span>
        </div>
      </section>

      <div className="section-heading">
        <h2>Software catalogue</h2>
      </div>

      <div className="infrastructure-grid">
        {softwareCatalogue.map(software => (
          <section className="panel" key={software.id}>
            <div
              className="large-symbol"
              style={{ color: software.colour }}
            >
              <QnoidIcon name={software.icon} size={36} />
            </div>

            <h3>{software.title}</h3>
            <p className="muted">{software.version}</p>
            <p style={{ margin: '14px 0', lineHeight: 1.7 }}>
              {software.description}
            </p>

            <span className="product-status">
              {software.releaseStatus}
            </span>

            <a
              className="explore"
              href={software.source}
              target="_blank"
              rel="noopener noreferrer"
            >
              View published source code &rarr;
            </a>

            {software.research && (
              <a className="explore" href={software.research}>
                View associated scientific research &rarr;
              </a>
            )}
          </section>
        ))}
      </div>
    </>
  )
}
