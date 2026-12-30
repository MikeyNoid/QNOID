import { useState } from 'react'
import CopyableFingerprint from '../../components/CopyableFingerprint'
import PackageFingerprint from '../../components/PackageFingerprint'
import ResearchMethodLabel from '../../components/ResearchMethodLabel'
import EvidencePackageDownload from '../../components/EvidencePackageDownload'
import PublicationNavigation from '../../components/PublicationNavigation'
import { DualLayerSection, ScientificMetrics, ScientificPanel, ScientificTerm } from '../../components/ScientificPublication'
import '../../components/ScientificCharts.css'
import QuantumShieldComparativeAnchor from './QuantumShieldComparativeAnchor'
import QuantumShieldBaselinePublication from './QuantumShieldBaselinePublication'
import assessment from './assessment.json'
import './ComparativeAssessment.css'

const sourceRoot = 'https://github.com/MikeyNoid/QNOID/tree/' + assessment.source_commit
const researchPath = '/research/quantumshield/04_comparative_analysis/comparative_blockchain_quantum_security_v1.0'
const hardwareReport = sourceRoot + '/research/quantumshield/05_QS001_shors_algorithm/experiment_002/hardware_run_001'
const sections = [
  ['objective', '01 — Research objective'],
  ['hardware', '02 — Previous QNOID research and IBM Heron'],
  ['architecture', '03 — How the blockchains differ'],
  ['comparison', '04 — Comparative architecture'],
  ['methodology', '05 — Independent mathematical research'],
  ['migration', '06 — Future security developments'],
  ['conclusion', '07 — Final research conclusion'],
  ['evidence', '08 — Evidence and verification'],
  ['references', 'Technical references and terminology'],
  ['baseline', 'Original baseline v0.1'],
].map(([id, title]) => ({ id: 'assessment-' + id, title }))

const rows = [
  ['Ordinary wallet authentication', 'secp256k1 ECDSA', 'Ed25519', 'Proof of knowledge'],
  ['Public identity', 'Keccak-derived address; signed EOA transactions reveal a recoverable public key', 'Ordinary wallet address is the public key', '256-bit hash-derived owner digest'],
  ['Direct Shor-class ownership route', 'Revealed signing public key', 'On-curve ordinary wallet public key', 'Not established for the examined owner relation'],
  ['Consensus and network', 'BLS validator signatures; separate data commitment considerations', 'Separate consensus and validator authentication mechanisms', 'Recursive state validity, proof of work; Ed25519 peer identity'],
  ['Other assumptions', 'Contract, custody and validator migration', 'Program, custody and validator migration', 'Concrete Poseidon2b, proof soundness, entropy and implementation'],
  ['Post-quantum migration at study date', 'In development', 'In development', 'Existing signatureless ownership architecture'],
  ['Unconditional quantum security established', 'No', 'No', 'No'],
]

const stages = [
  { id:'QS-PQ-01/02', title:'Architecture and field audit', plain:'Investigated the mathematical structure of Parano1d’s cryptography.', technical:'18 source-file integrity checks, binary-field irreducibility and matrix non-singularity; 138 external/inverse minors matched structural requirements. These are structural checks, not a complete cryptanalysis.' },
  { id:'QS-PQ-03/04', title:'Reversible arithmetic and search', plain:'Investigated reversible calculations and theoretical quantum search techniques.', technical:'1,360 synthetic multiplier and 343 S-box tests; reduced GF(16) reversible component validated on 256 basis states and 34 coherent forward/inverse checks. Generic quantum-query models are not complete attack circuits or hardware estimates.' },
  { id:'QS-PQ-05', title:'Conditional proof-security arithmetic', plain:'Independently reproduced specified calculations supporting the conditional proof-security model.', technical:'Eight pinned source hashes matched and 26 typed proof events were reproduced using exact Fraction arithmetic. The model’s numerical work floor and ideal envelope depend on its assumptions; neither is a general security rating or real-world attack probability.' },
  { id:'QS-PQ-06', title:'Network and consensus boundaries', plain:'Examined peer identity, mining and the boundary between network disruption and ownership.', technical:'69 synthetic threshold tests and eight conceptual acceptance checks. Ed25519 peer authentication remains quantum-exposed but does not directly grant ordinary spending or block-signing authority. Quantum work advantages do not by themselves imply invalid-state acceptance.' },
  { id:'QS-PQ-07', title:'Comparative synthesis', plain:'Compared the findings across all three blockchains, separating current architecture from future migration.', technical:'Compared ordinary native authorisation, consensus and migration context. No universal quantum-security ranking was established.' },
  { id:'QS-PQ-08A', title:'Poseidon2b arithmetic and differential validation', plain:'Performed further mathematical checks on individual Poseidon2b components.', technical:'43,688 bilinear coefficient checks, 12,756 multiplier forward/inverse pairs, 674 S-box pairs, 72 coherent and 72 full-register inverse checks, and 65,884 reduced-field differential checks. Exact local x⁷ differential uniformity of six in GF(2¹²⁸) agrees with published mathematics. This is not a bound on the full permutation, an attack probability or a production exploit.' },
]
const references = [
  ['Complete comparative research and source references', sourceRoot + researchPath],
  ['Ethereum account architecture', 'https://ethereum.org/developers/docs/accounts/'],
  ['Ethereum post-quantum roadmap', 'https://pq.ethereum.org/plan/'],
  ['Solana wallets and public keys', 'https://solana.com/developers/docs/core/wallets'],
  ['Solana post-quantum transaction signing', 'https://solana.com/upgrades/post-quantum-transaction-signing'],
  ['Parano1d signatureless ownership', 'https://docs.parano1d.org/concepts/signatureless-ownership'],
  ['Parano1d certificate evidence and conditions', 'https://noid.network/evidence'],
  ['Shor — polynomial quantum discrete logarithms', 'https://arxiv.org/abs/quant-ph/9508027'],
  ['Poseidon2b publication', 'https://opencryptology.org/2025/1893/versions/20251012T212925Z.pdf'],
]
const terms = [
  ['Shor’s algorithm', 'A quantum algorithm for integer factorisation and discrete logarithms, given sufficient quantum resources.'],
  ['Grover’s algorithm', 'A quantum search algorithm providing a quadratic improvement in generic search queries, under ideal assumptions.'],
  ['Poseidon2b', 'The hash construction used in the examined Parano1d ownership design. The security of the concrete fixed primitive requires separate analysis.'],
  ['Proof of knowledge', 'A cryptographic proof that the prover knows an appropriate secret witness.'],
  ['Proof soundness', 'A security property requiring that an adversary cannot produce an accepted proof without meeting the relevant conditions.'],
  ['SHA-256', 'A cryptographic fingerprint of file bytes. Matching fingerprints establish file integrity, not scientific correctness.'],
]

function HardwareChart() {
  const [mode, setMode] = useState<'count' | 'share'>('count')
  const total = 4096
  const categories = [
    { label:'Factor-supporting', count:1294, color:'#73FEC4' },
    { label:'Uninformative zero-phase', count:1105, color:'#91AAA2' },
    { label:'Other measurements', count:1697, color:'#BBA5F5' },
  ]
  return <div className="science-chart">
    <div className="science-chart-tabs">
      <button type="button" aria-pressed={mode === 'count'} className={mode === 'count' ? 'active' : ''} onClick={() => setMode('count')}>Measurement counts</button>
      <button type="button" aria-pressed={mode === 'share'} className={mode === 'share' ? 'active' : ''} onClick={() => setMode('share')}>Share of all measurements</button>
    </div>
    {categories.map(item => <div className="science-bar-row" key={item.label}>
      <div className="science-bar-label"><span>{item.label}</span><strong>{mode === 'count' ? item.count.toLocaleString('en-GB') : (100*item.count/total).toFixed(2)+'%'}</strong></div>
      <div className="science-bar-track" aria-label={item.label + ': ' + item.count + ' of ' + total}><div className="science-bar-fill" style={{width: (100*item.count/total)+'%', background:item.color}} /></div>
    </div>)}
    <p className="science-chart-note">4,096 total measurements. 1,294 supported factor recovery (31.5918% of all measurements); 1,105 zero-phase outcomes provided no useful period information. The remaining 1,697 outcomes did not support factor recovery. This reduced-scale factorisation experiment did not recover a blockchain private key.</p>
  </div>
}

export default function QuantumShieldComparativePublication() {
  const manifest = assessment.files.find(file => file.filename === 'CONCLUSION_MANIFEST.json')
  return <article className="science-publication comparative-assessment" id="assessment-top" tabIndex={-1}>
    <header className="science-publication-header">
      <div className="science-eyebrow">QNOID SHIELD / QUANTUMSHIELD</div>
      <h1>{assessment.title}</h1>
      <p>Ethereum · Solana · Parano1d — independent mathematical research into blockchain ownership under future quantum threats, informed by prior IBM Heron experiments.</p>
      <div className="science-tags"><span>Comparative assessment complete</span><span>Conditional findings</span><span>Research v1.0 · 30 December 2026</span></div>
      <div className="comparative-methods"><ResearchMethodLabel publicationId={assessment.publication_id} /></div>
    </header>
    <PackageFingerprint publicationId={assessment.publication_id} />
    <PublicationNavigation sections={sections} />
    <ScientificMetrics metrics={[
      {label:'Blockchains investigated',value:'3'},
      {label:'Original research files',value:'15'},
      {label:'Evidence archives',value:'8'},
      {label:'IBM Heron physical qubits used (both stages)',value:String(assessment.hardware_usage.active_physical_qubits)},
    ]}/>

    <div id="assessment-objective" className="publication-section-anchor" tabIndex={-1}>
      <DualLayerSection title="01 — Research objective"
        scientific={<p>Compare native wallet-authorisation architectures under equivalent quantum threat assumptions, identifying structural differences, theoretical vulnerabilities and independent security requirements. Scope: ordinary native ownership and relevant consensus/network dependencies, not all contracts, custody or future upgrades.</p>}
        accessible={<p>We investigated whether future quantum computers could threaten the technology that protects ownership of cryptocurrency, and whether Parano1d’s different approach offers an advantage over conventional blockchain security.</p>}/>
    </div>
    <div id="assessment-hardware" className="publication-section-anchor" tabIndex={-1}>
      <DualLayerSection title="02 — Previous QNOID research and IBM Heron"
        scientific={<p>The assessment builds on earlier QuantumShield mathematical validation, reversible arithmetic, ideal simulation and the physical Shor order-finding experiment QS-001 EXP-002 on IBM Fez (Heron). The earlier reduced-scale factorisation experiment used six active physical qubits on IBM Fez; four were measured. The later comparative assessment continued the mathematical work.</p>}
        accessible={<p>Rather than relying entirely on other people’s work, QNOID has already tested a fundamental quantum algorithm on real IBM hardware. Those earlier experiments informed our later mathematics. Factoring a small number is not the same as breaking the cryptography of a production blockchain.</p>}/>
      <ScientificPanel title="QNOID Shor test — IBM Heron (Fez)">
        <div className="science-tags"><span>Historical physical hardware evidence</span><span>QS-001 EXP-002 · corrected analysis v2</span></div>
        <ScientificMetrics metrics={[
          {label:'Measurements',value:'4,096'},
          {label:'Factor-supporting',value:'1,294'},
          {label:'Of all measurements',value:'31.59%'},
          {label:'Active physical qubits',value:String(assessment.hardware_usage.active_physical_qubits)},
        ]}/>
        <HardwareChart/>
        <p className="science-chart-note">Across both research stages: one recorded physical IBM Heron job, six active physical qubits (four measured) and 4,096 shots. The submitted circuit occupied a 156-qubit compiled register; idle qubits are not counted as active. The source QPY was checked against its preserved fingerprint before counting.</p>
        <p><a href={hardwareReport} target="_blank" rel="noopener noreferrer">View original hardware analysis and evidence on GitHub</a></p>
      </ScientificPanel>
    </div>
    <div id="assessment-architecture" className="publication-section-anchor" tabIndex={-1}>
      <DualLayerSection title="03 — How the blockchains differ"
        scientific={<><p>Ethereum ordinary externally owned accounts use secp256k1 ECDSA; signed transactions reveal a recoverable public key. Solana ordinary on-curve wallets use Ed25519 public keys as addresses. Both rely on elliptic-curve discrete logarithms, which Shor’s algorithm can solve in polynomial time on a sufficiently capable fault-tolerant quantum computer.</p><p>Parano1d v2.1.0 uses domain-separated Poseidon2b owner commitments and proof-of-knowledge authorisation, not an elliptic-curve wallet signature. No applicable direct Shor-style reduction to its restricted, truncated owner map was established.</p></>}
        accessible={<><p>Ethereum and Solana normally prove spending authority with digital signatures. A powerful enough future quantum computer could threaten the mathematics behind exposed signing keys.</p><p>Parano1d instead proves knowledge of a secret linked to a hash-derived owner address. It avoids that particular signing-key vulnerability, but the remaining security mechanisms still need assessment.</p></>}/>
      <ScientificPanel title="Native ownership at a glance">
        <div className="comparative-network-grid">
          <div className="science-technical"><h3>Ethereum</h3><p>secp256k1 ECDSA</p><p>Direct Shor exposure for revealed public keys.</p><p>Accounts that have not revealed a signing public key, smart accounts and alternative authentication require separate treatment.</p></div>
          <div className="science-technical"><h3>Solana</h3><p>Ed25519</p><p>Ordinary wallet addresses expose signing public keys.</p><p>Program-derived addresses and post-quantum vaults are separate cases.</p></div>
          <div className="science-accessible"><h3>Parano1d</h3><p>Poseidon2b + proof of knowledge</p><p>No direct elliptic-curve ownership route in the examined model.</p><p>Hash, proof, peer identity, mining and implementation remain distinct security considerations.</p></div>
        </div>
      </ScientificPanel>
    </div>
    <div id="assessment-comparison" className="publication-section-anchor" tabIndex={-1}>
      <ScientificPanel title="04 — Comparative architecture">
        <div className="formatted-scientific-report"><div className="report-table-scroll"><table>
          <thead><tr>{['Security feature','Ethereum','Solana','Parano1d'].map(x => <th key={x} scope="col">{x}</th>)}</tr></thead>
          <tbody>{rows.map(r => <tr key={r[0]}><th scope="row">{r[0]}</th>{r.slice(1).map((x,i) => <td key={i}>{x}</td>)}</tr>)}</tbody>
        </table></div><p>Comparison of the examined architectures on 30 December 2026. These are threat categories, not percentage-based security ratings.</p></div>
      </ScientificPanel>
      <DualLayerSection title="Why removing signatures matters"
        scientific={<p>Shor’s algorithm threatens the relation Q = kG underlying exposed conventional signing keys. Ideal generic single-target search of a full-entropy 256-bit secret has order 2²⁵⁶ classical queries and order 2¹²⁸ quantum queries using Grover’s algorithm. These ideal query references are not actual circuit costs, security guarantees or timelines; concrete hash structure, entropy, multiplicity and proof weaknesses can change the analysis.</p>}
        accessible={<p>Solving a curve-based public-key problem and searching for a secret behind a hash are different mathematical tasks. Removing the first route is a structural advantage, not proof that the second task or every other part of the network is impossible to attack.</p>}/>
    </div>
    <div id="assessment-methodology" className="publication-section-anchor" tabIndex={-1}>
      <ScientificPanel title="05 — Independent QNOID mathematical research">
        <p>Expand each completed research stage for its scope, methods and limitations.</p>
        {stages.map(s => <details className="science-term" key={s.id}><summary>{s.id} — {s.title}</summary><p><strong>In plain English:</strong> {s.plain}</p><p><strong>Scientific explanation:</strong> {s.technical}</p></details>)}
        <ScientificMetrics metrics={[
          {label:'Bilinear coefficient checks',value:'43,688'},
          {label:'Multiplier forward/inverse pairs',value:'12,756'},
          {label:'S-box pairs',value:'674'},
          {label:'Reduced-field differential checks',value:'65,884'},
        ]}/>
        <p className="science-chart-note">QS-PQ-08A mathematical checks, not hardware shots. Test counts refer to different mathematical objects; they are not measures of relative network security.</p>
      </ScientificPanel>
    </div>
    <div id="assessment-migration" className="publication-section-anchor" tabIndex={-1}>
      <DualLayerSection title="06 — Future quantum-security developments"
        scientific={<><p>As documented in the 30 December 2026 assessment, Ethereum’s published plan targeted H1 2027 (consensus PQ Orbit scheduling with final parameters and activation open; validator BLS migration not yet live in the cited status). Solana’s 17 December 2026 update targeted February 2027 for native asset and consensus safety; native ML-DSA-44 signers were accepted for implementation but not activated on mainnet in the cited status. Full consensus replacement is a separate milestone.</p><p>Parano1d’s existing signatureless owner relation is a different architecture, not evidence of unconditional network-wide resilience.</p></>}
        accessible={<><p>Ethereum and Solana are developing future quantum-security upgrades. Our comparison is of their ordinary ownership mechanisms at the study date, not a prediction of how secure future network versions will be.</p><p>Published dates are targets, not completed migrations or guarantees. The comparison should be reviewed after upgrades.</p></>}/>
    </div>
    <div id="assessment-conclusion" className="publication-section-anchor" tabIndex={-1}>
      <DualLayerSection title="07 — Final research conclusion"
        scientific={<p>In the examined native wallet-authorisation models, Parano1d v2.1.0 has a meaningful structural advantage against Shor-class threats relative to conventional Ethereum secp256k1 ECDSA and Solana Ed25519 ownership, conditional on the adversary being able to solve exposed curve discrete logarithms but unable to defeat the actual hash mapping, proof knowledge soundness or native validation within its budget. The study does not establish a universal ranking, quantum immunity or numerical security level.</p>}
        accessible={<p>Parano1d’s signatureless ownership offers an advantage against the particular future quantum attack that targets conventional wallet signatures. That is meaningful, but does not mean all parts of Parano1d are quantum-proof.</p>}/>
      <ScientificPanel title="Comparative findings at a glance">
        <figure className="comparative-conclusion-figure">
          <img src="/research/quantumshield/comparative/shor-test-ibm-heron.webp" width={1672} height={941} loading="lazy" decoding="async" alt="Shor test and prior IBM Heron research, 30 December 2026. Direct Shor exposure: present for Ethereum secp256k1 ECDSA and ordinary Solana Ed25519 wallets; absent for Parano1d's examined Poseidon2b and proof ownership route. Absence does not establish complete quantum resistance." />
          <figcaption>Visual summary of the 30 December 2026 research. The comparison concerns ordinary native wallet ownership (with exposed signing public keys), not overall network security. The IBM Heron experiment was a reduced-scale demonstration; no production blockchain cryptography was broken.</figcaption>
        </figure>
      </ScientificPanel>
      <ScientificPanel title="What remains unproven">
        <div className="formatted-scientific-report">
          <ul><li>Joint soundness of the accepted proof families under adaptive scheduling and ancestry: the coupled all-root composition condition.</li><li>Concrete fixed Poseidon2b deviation bounds for the actual primitive and full adversary class, not only reduced mathematical tests or an idealised hash.</li><li>Secret entropy, proof-system implementation, state installation, peer authentication and mining/availability considerations.</li></ul>
          <p>Zero knowledge hides a secret; knowledge soundness is a separate requirement that the proof cannot be forged. Neither global condition was established by this work. No 256-bit key recovery, production hash break, native proof forgery or production blockchain compromise was demonstrated.</p>
        </div>
      </ScientificPanel>
    </div>
    <div id="assessment-evidence" className="publication-section-anchor" tabIndex={-1}>
      <DualLayerSection title="08 — Evidence and verification"
        scientific={<p>Seven earlier stage archives and five chained manifests were reverified during the conclusion checkpoint. The 15-file release and historical hardware analysis are preserved in the dashboard package. Archive integrity checks are distinct from re-running the scientific experiments or independently authenticating hardware origin.</p>}
        accessible={<p>You can download the evidence, copy its fingerprints and check them in the Verification tab. Matching fingerprints show the files have not changed against the recorded catalogue; they do not by themselves prove the research is correct.</p>}/>
      {manifest && <ScientificPanel title="Final research manifest fingerprint"><div className="science-fingerprint"><strong>SHA-256 Fingerprint</strong><CopyableFingerprint value={manifest.sha256}/></div><p>Copy this fingerprint into the dashboard Verification page to verify its containing research package and the manifest itself.</p></ScientificPanel>}
      <QuantumShieldComparativeAnchor />
      <EvidencePackageDownload publicationId={assessment.publication_id} showAnchorStatus={false} showFingerprintDownload={false} limitationOverride="The comparative assessment is theoretical and mathematical, not peer reviewed, and uses earlier physical IBM Heron evidence. No production cryptography was broken. Fingerprint verification establishes byte integrity, not scientific correctness."/>
      <ScientificPanel title="Individual research files and fingerprints">
        <p>All original release files, supporting historical measurement analysis, and wrapper metadata can be downloaded individually. Every SHA-256 value can be copied and tested in the Verification tab.</p>
        {assessment.files.map(file => <details className="science-term comparative-file" key={file.path}>
          <summary>{file.path}</summary>
          <p>{file.bytes.toLocaleString('en-GB')} bytes · {file.category.replaceAll('_',' ')}</p>
          <p><a href={file.download_url} download>Download file</a></p>
          <div className="science-fingerprint"><strong>SHA-256 Fingerprint</strong><CopyableFingerprint value={file.sha256}/></div>
        </details>)}
      </ScientificPanel>
    </div>
    <div id="assessment-references" className="publication-section-anchor" tabIndex={-1}>
      <ScientificPanel title="Technical references and terminology">
        <div className="formatted-scientific-report"><p>References recorded in the dated research assessment; see the full original report for its complete bibliography.</p><ul>{references.map(([label,url]) => <li key={url}><a href={url} target="_blank" rel="noopener noreferrer">{label}</a></li>)}</ul></div>
        {terms.map(([term,definition]) => <ScientificTerm key={term} term={term} definition={definition}/>)}
      </ScientificPanel>
    </div>
    <div id="assessment-baseline" className="publication-section-anchor" tabIndex={-1}>
      <ScientificPanel title="Original comparative baseline v0.1">
        <p>The 25 December 2026 initial research, original documents and original evidence package remain unchanged as historical records. Its initial statuses do not replace the completed v1.0 assessment above.</p>
        <details className="science-term"><summary>Read preserved original baseline publication</summary><QuantumShieldBaselinePublication embedded/></details>
      </ScientificPanel>
    </div>
  </article>
}
