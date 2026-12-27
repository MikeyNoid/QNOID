import F11ResearchAnchor from './F11ResearchAnchor'
import PublicationNavigation from '../../components/PublicationNavigation'
import '../../experiment012/Experiment012Evidence.css'

import {
  ScientificMetrics,
  DualLayerSection,
  ScientificPanel,
  ScientificTerm,
  EvidenceFingerprint,
} from '../../components/ScientificPublication'

import F11ResourceCharts from './F11ResourceCharts'
import evidence from './evidence.json'

const sections = [
  { id: 'objective', title: '01 - Research objective' },
  { id: 'curve', title: '02 - Mathematical architecture' },
  { id: 'methodology', title: '03 - Research methodology' },
  { id: 'validation', title: '04 - Mathematical validation' },
  { id: 'resources', title: '05 - Resource comparisons' },
  { id: 'integration', title: '06 - Coherent integration' },
  { id: 'limitations', title: '07 - Research limitations' },
  { id: 'conclusion', title: '08 - Scientific conclusion' },
  { id: 'verification', title: '09 - Evidence and verification' },
  { id: 'evidence', title: 'Original research documents' },
  { id: 'terminology', title: 'Scientific terminology' },
]

const documents = [
  {
    name: 'F11 prime-field research',
    file: 'MODULO_11_PRIME_FIELD_RESEARCH.md',
    sha256: 'b3184719f611e40361f897aba75cb8f0027a9862c425137d08427b2917d0a1c3',
  },
  {
    name: 'F11 elliptic curve research',
    file: 'MODULO_11_ELLIPTIC_CURVE_RESEARCH.md',
    sha256: '5d89991a9af14e224f44f91f8b3d9eafc876b5f98085d742ca9d851b698319dd',
  },
  {
    name: 'Consolidated mathematical evidence',
    file: 'consolidated_mathematical_evidence.json',
    sha256: 'd3a4d97df2264c484c337b14ad7994ee9f16a6e9939c8b9afa86727b9ce49b06',
  },
  {
    name: 'SHA-256 verification manifest',
    file: 'SHA256SUMS.txt',
    sha256: '8db21c629de2e5a68fcf347f24f7de7392319a6a4de7a221ec52961a4c56e87d',
  },
]

const downloadBase =
  import.meta.env.BASE_URL +
  'research/quantumshield/f11/'

const terms = [
  ['Finite field', 'A finite set of numbers with defined arithmetic operations. F11 uses arithmetic modulo 11.'],
  ['Elliptic curve', 'A mathematical structure whose points form a group under a defined addition operation.'],
  ['Generator', 'A point whose repeated addition generates the cyclic group under investigation.'],
  ['Group order', 'The number of elements in the mathematical group.'],
  ['Reversible arithmetic', 'Arithmetic implemented so that its inputs can be recovered by reversing the operation.'],
  ['Logical qubit', 'A qubit in the abstract circuit model, before physical hardware mapping.'],
  ['Circuit depth', 'The number of sequential layers of operations in a quantum circuit.'],
  ['Quantum Fourier transform', 'A quantum transformation between computational and Fourier representations.'],
  ['Workspace leakage', 'Probability outside the intended clean auxiliary-register state.'],
  ['Uncomputation', 'Reversing intermediate calculations to restore auxiliary registers.'],
  ['Fidelity', 'A measure of agreement between quantum states.'],
  ['SHA-256', 'A cryptographic hash function used to fingerprint digital evidence.'],
  ['Evidence NFT', 'A blockchain token used to associate an immutable on-chain record with scientific evidence fingerprints.'],
]

export default function F11ResearchPublication() {
  const completed = evidence.components.filter(
    item => item.reported_validation_status === 'PASS'
  ).length

  return (
    <article
      className="science-publication"
      id="publication-top"
      tabIndex={-1}
    >
      <header className="science-publication-header">
        <div className="science-eyebrow">
          QNOID SHIELD / QUANTUMSHIELD
        </div>
        <h1>F11 Reversible Elliptic Curve Arithmetic</h1>
        <p>
          Mathematical development, coherent simulation
          and comparative logical circuit resources.
        </p>
        <div className="science-tags">
          <span>Mathematical research complete</span>
          <span>Ideal simulation</span>
          <span>QS-HERON-052 v1.0.0</span>
        </div>
      </header>

      <PublicationNavigation sections={sections} />

      <ScientificMetrics metrics={[
        {
          label: 'Mathematical milestones',
          value: completed + '/' + evidence.components.length,
        },
        {
          label: 'Field modulus',
          value: String(evidence.field_modulus),
        },
        {
          label: 'Group order',
          value: String(evidence.curve.group_order),
        },
        {
          label: 'Resource comparisons',
          value: String(evidence.historical_resource_comparisons.length),
        },
      ]} />

      <div id="objective" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="01 - Research objective"
          scientific={<p>
            Develop and validate reversible prime-field
            and elliptic curve arithmetic over F11,
            preserving coherent quantum behaviour and
            clean auxiliary registers.
          </p>}
          accessible={<p>
            We are building the mathematical operations
            a quantum computer needs to work with
            simplified elliptic curve cryptography.
          </p>}
        />
      </div>

      <div id="curve" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="02 - Mathematical architecture"
          scientific={<>
            <p>The educational curve is defined by:</p>
            <p><strong>y squared = x cubed + 2x + 7 (mod 11)</strong></p>
            <p>
              Generator G = (6, 2), group order 7,
              coordinate width 4 bits and scalar width 3 bits.
            </p>
            <p>
              The canonical point representation includes
              an explicit point-at-infinity indicator.
            </p>
          </>}
          accessible={<p>
            We use a deliberately small mathematical
            system so that its operations can be checked
            thoroughly before considering larger systems.
          </p>}
        />
      </div>

      <div id="methodology" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="03 - Research methodology"
          scientific={<p>
            The architecture combines reversible modular
            addition, doubling, multiplication, squaring,
            inversion, elliptic curve point operations,
            scalar multiplication and exact order-seven
            Fourier register preparation.
          </p>}
          accessible={<p>
            Each mathematical building block was developed
            and tested before being combined into a larger
            coherent quantum circuit.
          </p>}
        />
      </div>

      <div id="validation" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="04 - Mathematical validation"
          scientific={<p>
            Validation included classical reference
            calculations, exhaustive valid-domain tests
            where specified, coherent superposition tests,
            inverse operations and workspace restoration.
            The consolidated evidence records the scope
            and limitations of each validation stage.
          </p>}
          accessible={<p>
            We checked that the calculations produce
            the expected answers, work in superposition
            and can be reversed without leaving unwanted
            information behind.
          </p>}
        />

        <ScientificPanel title="Mathematical milestone status">
          <div className="science-table-scroll">
            <table className="science-chart-table" style={{ width: "100%", minWidth: 0, tableLayout: "fixed" }}>
              <thead>
                <tr>
                  <th scope="col">Milestone</th>
                  <th scope="col" style={{ width: "28%", whiteSpace: "normal" }}>Validation</th>
                </tr>
              </thead>
              <tbody>
                {evidence.components.map(item => (
                  <tr key={item.component}>
                    <th scope="row" style={{ whiteSpace: "normal", overflowWrap: "anywhere" }}>
                      {item.component}
                    </th>
                    <td>{item.reported_validation_status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p>
            Full milestone identities, methods and
            numerical results are preserved in the
            downloadable consolidated evidence.
          </p>
        </ScientificPanel>
      </div>

      <div id="resources" className="publication-section-anchor" tabIndex={-1}>
        <ScientificPanel title="05 - Comparative logical resources">
          <F11ResourceCharts />
        </ScientificPanel>
      </div>

      <div id="integration" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="06 - Coherent mathematical integration"
          scientific={<>
            <p>
              The integrated fixed-generator circuit uses
              80 logical qubits, 151,525 logical gates
              and a logical depth of 135,822.
            </p>
            <p>
              Seven valid scalar components are coherently
              mapped to their corresponding generator
              multiples, with an ideal probability of 1/7
              per component.
            </p>
            <p>
              Reported ideal-state fidelity:
              {' '}{evidence.integration_metrics.fidelity.toPrecision(16)}.
              Reported workspace leakage:
              {' '}{evidence.integration_metrics.workspace_leakage}.
            </p>
          </>}
          accessible={<p>
            The separate mathematical operations now
            work together as a coherent quantum calculation
            in ideal simulation. This is not yet a complete
            quantum discrete-logarithm recovery experiment.
          </p>}
        />
      </div>

      <div id="limitations" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="07 - Research limitations"
          scientific={<>
            <p>
              The integrated F11 circuit has not been
              executed on physical quantum hardware.
              Logical resource counts are not physical
              transpilation or error-rate measurements.
            </p>
            <p>
              F11 and F17 are different problem sizes.
              Their comparisons do not establish
              equivalent-size optimisation performance.
            </p>
            <p>
              Complete discrete-logarithm recovery and
              production cryptographic vulnerability have
              not been demonstrated by this publication.
            </p>
          </>}
          accessible={<p>
            The mathematics has been tested successfully
            in simulation. That does not mean we have
            broken a real blockchain wallet or established
            that the circuit will run successfully on
            today's quantum computers.
          </p>}
        />
      </div>

      <div id="conclusion" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="08 - Scientific conclusion"
          scientific={<p>
            The preserved results establish a validated
            reversible F11 arithmetic foundation and
            coherent fixed-generator integration under
            the documented ideal simulation assumptions.
          </p>}
          accessible={<p>
            We have completed an important mathematical
            foundation for our wider QuantumShield
            investigation. Further algorithm development
            and physical testing remain separate stages.
          </p>}
        />
      </div>

      <div id="verification" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="09 - Evidence and verification"
          scientific={<>
            <p>
              Original research documents and consolidated
              evidence are preserved with SHA-256
              fingerprints and published in the QNOID
              GitHub repository.
            </p>
            <p>
              The F11 scientific evidence commitment is associated
              with NFT002 in the QNOID Scientific Evidence
              Series on Parano1d. Confirmation and receipt
              verification were reported by the QNOID wallet.
              File integrity does not independently prove
              scientific correctness.
            </p>
          </>}
          accessible={<p>
            Anyone can download our original research
            and compare its digital fingerprints.
            Our second scientific evidence NFT provides a
            blockchain reference to the preserved research
            commitment. The NFT records evidence integrity;
            it does not prove scientific correctness.
          </p>}
        />
      </div>

      <div id="evidence" className="publication-section-anchor" tabIndex={-1}>
        <ScientificPanel title="Original research documents">
          <div className="experiment-evidence">
            <F11ResearchAnchor />
            <div className="experiment-evidence-block">
              {documents.map(document => (
                <a
                  key={document.file}
                  className="experiment-evidence-download"
                  href={downloadBase + document.file}
                  download={document.file}
                >
                  <div>
                    <strong>{document.name}</strong>
                    <span>{document.file}</span>
                  </div>
                  <span className="evidence-download-label">
                    Download
                  </span>
                </a>
              ))}
            </div>

            <div className="experiment-evidence-block">
              <h3>Publication source fingerprints</h3>
              {documents.map(document => (
                <EvidenceFingerprint
                  key={document.file}
                  label={document.file}
                  sha256={document.sha256}
                />
              ))}
            </div>

            <p>
              <a
                href="https://github.com/MikeyNoid/QNOID/blob/5528e78737e93372192e66e8f8d8eb5d6184128f/research/quantumshield/heron_math/MODULO_11_ELLIPTIC_CURVE_RESEARCH.md"
                target="_blank"
                rel="noreferrer"
              >
                View original GitHub scientific publication
              </a>
            </p>
          </div>
        </ScientificPanel>
      </div>

      <div id="terminology" className="publication-section-anchor" tabIndex={-1}>
        <ScientificPanel title="Scientific terminology">
          {terms.map(([term, definition]) => (
            <ScientificTerm
              key={term}
              term={term}
              definition={definition}
            />
          ))}
        </ScientificPanel>
      </div>
    </article>
  )
}
