import CopyableFingerprint from '../../components/CopyableFingerprint'
import PackageFingerprint from '../../components/PackageFingerprint'
import ResearchMethodLabel from '../../components/ResearchMethodLabel'
import EvidencePackageDownload from '../../components/EvidencePackageDownload'
import PublicationNavigation from '../../components/PublicationNavigation'
import ScientificReportRenderer from '../../components/ScientificReportRenderer'
import {
  ScientificMetrics,
  DualLayerSection,
  ScientificPanel,
  ScientificTerm,
} from '../../components/ScientificPublication'

import publication from './publication.json'
import baseline from './comparative-baseline.md?raw'
import researchIndex from './research-index.md?raw'

const sections = [
  { id: 'objective', title: '01 — Research objective' },
  { id: 'architecture', title: '02 — Cryptographic architecture' },
  { id: 'threats', title: '03 — Quantum threat assessment' },
  { id: 'methodology', title: '04 — Research methodology' },
  { id: 'hypotheses', title: '05 — Initial hypotheses' },
  { id: 'limitations', title: '06 — Research limitations' },
  { id: 'conclusion', title: '07 — Initial conclusion' },
  { id: 'verification', title: '08 — Evidence and verification' },
  { id: 'references', title: 'Technical references' },
  { id: 'evidence', title: 'Original research documents' },
  { id: 'terminology', title: 'Scientific terminology' },
]

const architecture = [
  ['Wallet authorisation', 'ECDSA', 'Ed25519', 'Signatureless ZK'],
  ['Hash security', 'Multiple constructions', 'Multiple constructions', 'Poseidon2b'],
  ['Proof security', 'Protocol-dependent', 'Protocol-dependent', 'ZK proof system'],
  ['Peer identity', 'Protocol-dependent', 'Protocol-dependent', 'Ed25519'],
  ['PQ migration', 'Under development', 'ML-DSA-44 development', 'PQ-oriented architecture'],
]

const hypotheses = [
  {
    id: 'H1',
    scientific: 'Conventional elliptic-curve signatures are vulnerable in principle to sufficiently capable quantum computers.',
    accessible: 'A powerful enough quantum computer could threaten conventional blockchain digital signatures.',
  },
  {
    id: 'H2',
    scientific: "Parano1d's signatureless spending architecture removes the conventional elliptic-curve wallet-signature attack surface.",
    accessible: 'Parano1d uses a different way to authorise spending, avoiding that particular signature-related vulnerability.',
  },
  {
    id: 'H3',
    scientific: 'Hash and zero-knowledge proof systems require separate quantum-security assessment.',
    accessible: 'Removing conventional signatures does not automatically make every other security mechanism quantum-resistant.',
  },
  {
    id: 'H4',
    scientific: 'Post-quantum signature standards provide practical alternatives for suitable blockchain applications.',
    accessible: 'New types of digital signatures may help blockchain networks defend against future quantum computers.',
  },
]

const references = [
  ['Ethereum post-quantum FAQ', 'https://pq.ethereum.org/faq/'],
  ['Ethereum quantum roadmap', 'https://ethereum.org/roadmap/security/quantum-resistance/'],
  ['Solana post-quantum signing', 'https://solana.com/upgrades/post-quantum-transaction-signing'],
  ['Solana SIMD-0759', 'https://github.com/solana-foundation/solana-improvement-documents/blob/main/proposals/0759-typed-transaction-signers.md'],
  ['Parano1d signatureless ownership', 'https://docs.parano1d.org/concepts/signatureless-ownership'],
  ['Parano1d architecture', 'https://docs.parano1d.org/architecture/overview'],
  ['Parano1d networking', 'https://docs.parano1d.org/architecture/networking'],
  ['Parano1d proof of work', 'https://docs.parano1d.org/protocol/proof-of-work'],
  ['NIST ML-DSA — FIPS 204', 'https://csrc.nist.gov/pubs/fips/204/final'],
  ['NIST SLH-DSA — FIPS 205', 'https://csrc.nist.gov/pubs/fips/205/final'],
]

const terms = [
  ['ECDSA', 'Elliptic Curve Digital Signature Algorithm, used to authenticate digital messages and transactions.'],
  ['Ed25519', 'A digital signature scheme based on elliptic-curve cryptography.'],
  ['BLS signatures', 'Pairing-based digital signatures that support signature aggregation.'],
  ['KZG commitments', 'Polynomial commitments based on algebraic cryptographic assumptions.'],
  ["Shor's algorithm", 'A quantum algorithm for integer factorisation and discrete logarithm problems, given sufficient quantum resources.'],
  ["Grover's algorithm", 'A quantum algorithm providing a quadratic query-complexity improvement for unstructured search.'],
  ['Poseidon2b', 'The hash construction identified in the preserved Parano1d architectural baseline. Its quantum-security properties require separate assessment.'],
  ['Zero-knowledge proof', 'A cryptographic proof that can establish a statement without revealing the underlying secret witness.'],
  ['Proof soundness', 'The property that prevents a prover from convincing a verifier of a false statement, under the specified security assumptions.'],
  ['GF(2^128)', 'A finite field containing 2 to the power of 128 elements, used in binary-field arithmetic.'],
  ['ML-DSA', 'A lattice-based post-quantum digital signature standard specified by NIST FIPS 204.'],
  ['SLH-DSA', 'A stateless hash-based digital signature standard specified by NIST FIPS 205.'],
  ['SHA-256', 'A cryptographic hash function producing a 256-bit fingerprint of data.'],
]

export default function QuantumShieldBaselinePublication({ embedded = false }: { embedded?: boolean } = {}) {
  return (
    <article className="science-publication" id="publication-top" tabIndex={-1}>
      <header className="science-publication-header">
        <div className="science-eyebrow">QNOID SHIELD / QUANTUMSHIELD</div>
        <h1>{publication.title}</h1>
        <p>Comparative cryptographic architecture and quantum threat assessment</p>
        <div className="science-tags">
          <span>Initial research</span>
          <span>Baseline v{publication.source_version}</span>
          <span>{publication.source_date}</span>
        </div>
      </header>

      <ResearchMethodLabel publicationId="quantumshield-comparative-baseline" />

      <PackageFingerprint publicationId="quantumshield-comparative-baseline" />

      <PublicationNavigation sections={sections} />

      <ScientificMetrics metrics={[
        { label: 'Networks investigated', value: String(publication.networks.length) },
        { label: 'Initial hypotheses', value: String(hypotheses.length) },
        { label: 'Preserved source documents', value: String(publication.sources.length) },
        { label: 'Technical references', value: String(references.length) },
      ]} />

      <div id="objective" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="01 — Research objective"
          scientific={<p>
            Compare the cryptographic architectures of Ethereum,
            Solana and Parano1d under equivalent quantum threat
            models. Identify potential vulnerabilities, existing
            mitigation work and research questions requiring
            independent investigation.
          </p>}
          accessible={<p>
            We want to understand how future quantum computers
            might affect three different blockchains, and whether
            their different security designs offer measurable
            advantages.
          </p>}
        />
      </div>

      <div id="architecture" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="02 — Cryptographic architecture"
          scientific={<>
            <p>Ethereum uses ECDSA over secp256k1 for externally
            owned accounts, BLS consensus signatures and KZG
            polynomial commitments.</p>
            <p>Solana uses Ed25519 transaction signatures and
            fee-payer authentication.</p>
            <p>The preserved Parano1d baseline describes a 256-bit
            wallet master secret, Poseidon2b address derivation,
            signatureless spending, zero-knowledge ownership proofs,
            binary-field arithmetic and Ed25519 peer identity.</p>
          </>}
          accessible={<>
            <p>Ethereum and Solana use conventional digital
            signatures to authorise transactions.</p>
            <p>Parano1d uses a different wallet ownership mechanism
            based on cryptographic proofs, although conventional
            signatures remain part of its peer identity architecture.</p>
          </>}
        />

        <ScientificPanel title="Comparative architecture">
          <div className="formatted-scientific-report">
            <div className="report-table-scroll">
              <table>
                <thead>
                  <tr>
                    <th scope="col">Security area</th>
                    <th scope="col">Ethereum</th>
                    <th scope="col">Solana</th>
                    <th scope="col">Parano1d</th>
                  </tr>
                </thead>
                <tbody>
                  {architecture.map(row => (
                    <tr key={row[0]}>
                      {row.map((cell, i) => (
                        <td key={i}>{cell}</td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p>Architecture descriptions from the preserved
            25 December 2026 baseline. External specifications
            have not been independently reverified for this publication.</p>
          </div>
        </ScientificPanel>
      </div>

      <div id="threats" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="03 — Quantum threat assessment"
          scientific={<>
            <p>Shor's algorithm threatens the discrete logarithm
            assumptions underlying ECDSA, Ed25519 and BLS when
            sufficient quantum computational resources are available.</p>
            <p>Grover's algorithm provides a quadratic improvement
            in generic search query complexity. Hash constructions,
            KZG commitments and proof systems require assessment
            under their respective security assumptions.</p>
            <p>Parano1d's wallet-secret derivation, Poseidon2b,
            proof soundness, binary-field security, Ed25519 peer
            identity and proof of work remain research subjects.</p>
          </>}
          accessible={<>
            <p>Future quantum computers could threaten some
            of the mathematics used to protect digital signatures.</p>
            <p>Parano1d avoids conventional signatures in ordinary
            wallet spending, but that does not prove that its
            complete security architecture is quantum-resistant.</p>
          </>}
        />

        <ScientificPanel title="Historical migration context">
          <div className="formatted-scientific-report">
            <p><strong>Ethereum:</strong> The baseline records
            post-quantum migration research and an H1 2027 roadmap
            target, not a completed migration.</p>
            <p><strong>Solana:</strong> The baseline records
            ML-DSA-44 development, edgenet testing and an expected
            February 2027 mainnet activation. Existing Ed25519
            accounts are not automatically migrated, and validator
            consensus protection is a separate research area.</p>
            <p><strong>Parano1d:</strong> Its PQ-oriented architecture
            requires independent assessment rather than acceptance
            of security claims without evidence.</p>
            <p>These are dated source-document statements.
            Current roadmap commitments have not been reverified.</p>
          </div>
        </ScientificPanel>
      </div>

      <div id="methodology" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="04 — Research methodology"
          scientific={<p>
            The proposed programme combines classical cryptographic
            analysis, reduced-size quantum circuits, simulation,
            IBM Quantum hardware experiments, resource estimation
            and reproducible statistical analysis. Theoretical,
            simulated and hardware findings must remain distinct.
          </p>}
          accessible={<p>
            We will investigate the mathematics, build smaller
            controlled demonstrations and use real quantum hardware
            where appropriate. Small demonstrations will not be
            presented as successful attacks on production blockchains.
          </p>}
        />
      </div>

      <div id="hypotheses" className="publication-section-anchor" tabIndex={-1}>
        <ScientificPanel title="05 — Initial scientific hypotheses">
          <p>All four hypotheses remain open to investigation
          within this historical baseline.</p>
          {hypotheses.map(item => (
            <DualLayerSection
              key={item.id}
              title={item.id}
              scientific={<p>{item.scientific}</p>}
              accessible={<p>{item.accessible}</p>}
            />
          ))}
        </ScientificPanel>
      </div>

      <div id="limitations" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="06 — Research limitations"
          scientific={<>
            <p>This publication is an initial comparative
            architectural assessment. It contains no new hardware
            measurements or quantitative security estimates.</p>
            <p>Equivalent security assumptions, resource
            requirements and proof-system properties require
            separate investigation.</p>
            <p>The historical research index contains planned
            statuses and differs from the baseline in its QS-004
            research identifier. Both originals remain preserved.</p>
          </>}
          accessible={<>
            <p>This is our research starting point, not proof
            that one blockchain is safer than another.</p>
            <p>The original planning documents are retained as
            historical records. Their project statuses should not
            be mistaken for our current development progress.</p>
          </>}
        />
      </div>

      <div id="conclusion" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="07 — Initial conclusion"
          scientific={<p>
            The architectural differences between Ethereum,
            Solana and Parano1d justify comparative experimental
            research. Overall quantum-security superiority has
            not been established by this baseline.
          </p>}
          accessible={<p>
            Parano1d takes a different approach to wallet security.
            That makes it worth investigating, but we need
            controlled evidence before claiming that it is
            more secure overall.
          </p>}
        />
      </div>

      <div id="verification" className="publication-section-anchor" tabIndex={-1}>
        <DualLayerSection
          title="08 — Evidence and verification"
          scientific={<p>
            Both publication source documents matched their
            recorded SHA-256 fingerprints during installation.
            External references have not been independently
            reverified. {!embedded && 'Blockchain anchoring has not been verified within the dashboard.'}
          </p>}
          accessible={<p>
            The dashboard preserves exact copies of our original
            research documents. Digital fingerprints help detect
            changes to those files, but do not prove that every
            scientific statement in them is correct.
          </p>}
        />
      </div>

      <div id="references" className="publication-section-anchor" tabIndex={-1}>
        <ScientificPanel title="Primary technical references">
          <div className="formatted-scientific-report">
            <p>References retained from the original baseline.
            Link availability and current contents have not
            been independently reverified.</p>
            <ul>
              {references.map(([label, url]) => (
                <li key={url}>
                  <a href={url} target="_blank" rel="noopener noreferrer">
                    {label}
                  </a>
                </li>
              ))}
            </ul>
          </div>
        </ScientificPanel>
      </div>

      <div id="evidence" className="publication-section-anchor" tabIndex={-1}>
        <EvidencePackageDownload publicationId="quantumshield-comparative-baseline" showAnchorStatus={!embedded} showFingerprintDownload={!embedded} limitationOverride={embedded ? "Comparative cryptographic research. Fingerprint verification establishes file integrity, not scientific correctness." : undefined} />
        <ScientificPanel title="Original research documents">
          {publication.sources.map(source => {
            const filename = source.original.split('/').pop()

            return (
              <div
                className="science-fingerprint"
                key={source.original}
              >
                <strong>
                  {filename} — {source.bytes.toLocaleString('en-GB')} bytes
                </strong>

                <CopyableFingerprint value={source.sha256} />


              </div>
            )
          })}

          {publication.sources.map(source => {
            const isIndex = source.publication_file === 'research-index.md'

            return (
              <details
                className="science-term"
                key={source.original}
              >
                <summary>
                  {isIndex
                    ? 'Read original historical research index'
                    : 'Read original comparative baseline'}
                </summary>

                <ScientificReportRenderer
                  markdown={isIndex ? researchIndex : baseline}
                />
              </details>
            )
          })}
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