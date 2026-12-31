import data from './ownership.json'
import evidence from './publication-evidence.json'
import { DualLayerSection, ScientificPanel, ScientificMetrics, EvidenceFingerprint, ScientificTerm } from '../components/ScientificPublication'
import CopyableFingerprint from '../components/CopyableFingerprint'
import PublicationNavigation from '../components/PublicationNavigation'
import ResearchMethodLabel from '../components/ResearchMethodLabel'
import '../experiment012/Experiment012Evidence.css'
import './Parano1dResearch.css'

const sections = [
  ...data.sections.map((section, i) => ({ id:'ownership-'+section.id, title:`0${i+1} — ${section.title}` })),
  { id:'ownership-evidence', title:'Evidence and verification' },
  { id:'ownership-terminology', title:'Technical terminology and references' },
]
const matrix = [[5,7,1,3],[4,6,1,1],[1,3,5,7],[1,1,4,6]]
const inverse = [[232,35,70,174],[232,232,141,101],[70,174,232,35],[141,101,232,232]]
function Matrix({ label, values }: { label: string; values: number[][] }) {
  return <figure className="ownership-matrix">
    <figcaption>{label}</figcaption>
    <table aria-label={label}><tbody>{values.map((row,i)=><tr key={i}>{row.map((n,j)=><td key={j}>{n}</td>)}</tr>)}</tbody></table>
  </figure>
}
function FileDownload({ label, file }: { label: string; file: { name:string; sha256:string; bytes:number; url:string } }) {
  return <div className="experiment-evidence-block">
    <a className="experiment-evidence-download" href={file.url} download={file.name}>
      <div><strong>{label}</strong><span>{file.name}</span><span>{(file.bytes/1024).toFixed(1)} KiB</span></div>
      <span className="evidence-download-label">Download</span>
    </a>
    <EvidenceFingerprint label={label+' — SHA-256 fingerprint'} sha256={file.sha256}/>
  </div>
}

export default function OwnershipPublication({ onVerify }: { onVerify: () => void }) {
  return <article className="science-publication ownership-publication" id="ownership-top" tabIndex={-1}>
    <header className="science-publication-header ownership-header">
      <div className="science-eyebrow">PARANO1D BLOCKCHAIN RESEARCH / FORMAL VERIFICATION</div>
      <h1>{data.title}</h1>
      <p>{data.subtitle}. Independent assessment, reproduction and validation of the published ownership proofs.</p>
      <div className="science-tags"><span>✓ Verification complete</span><span>Publication v1.0.0 · {data.date}</span></div>
      <div className="ownership-method"><ResearchMethodLabel method={{ kind:'formal-verification', label:'Machine-checked formal verification', backend:'Lean 4.37.1', description:'Lean proof checking and independent classical mathematical reconstruction. No IBM Quantum hardware used.' }}/></div>
    </header>
    <div className="qnoid-package-fingerprint">
      <h2>Complete research evidence — SHA-256 fingerprint</h2>
      <p>The complete evidence archive contains the original workstation results, independent reference checks, research paper and manifest. Copy this fingerprint into QNOID Verify to check all 71 files.</p>
      <CopyableFingerprint value={evidence.archive.sha256}/>
      <a className="explore" href={evidence.archive.url} download={evidence.archive.name}>Download complete evidence package →</a>
      <button type="button" className="qnoid-copy-button ownership-verify-link" onClick={onVerify}>Open QNOID Verify →</button>
    </div>
    <ScientificMetrics metrics={[
      {label:'Named Lean theorems',value:'17 / 17'},
      {label:'Production source fingerprints',value:'13 / 13'},
      {label:'512-bit basis-vector inverse checks',value:'1,024 / 1,024'},
      {label:'Full-round transition comparisons',value:'198 / 198'},
    ]}/>
    <PublicationNavigation sections={sections}/>
    {data.sections.map((section,i)=><div id={'ownership-'+section.id} className="publication-section-anchor" tabIndex={-1} key={section.id}>
      <DualLayerSection title={`0${i+1} — ${section.title}`} scientific={<>{section.scientific.map((p,j)=><p key={j}>{p}</p>)}</>} accessible={<>{section.accessible.map((p,j)=><p key={j}>{p}</p>)}</>}/>
      {section.id==='mathematical-assessment'&&<ScientificPanel title="Machine-checked result">
        <div className="ownership-proof-grid">
          <div><code>recoverAddress</code><p>Valid private trace ⇒ derived target from its recovered secret.</p><span className="ownership-pass">✓ Lean accepted</span></div>
          <div><code>traceIffAddress</code><p>Valid trace exists ⇔ secret deriving the target exists, under both inverse hypotheses.</p><span className="ownership-pass">✓ Lean accepted</span></div>
        </div>
        <p className="ownership-note">Both theorems were accepted by Lean under their stated inverse-function hypotheses.</p>
      </ScientificPanel>}
      {section.id==='independent-verification'&&<ScientificPanel title="Initial production mixing and inverse">
        <div className="ownership-matrices"><Matrix label="Production MDS_FULL" values={matrix}/><Matrix label="Independently derived inverse" values={inverse}/></div>
        <div className="ownership-mini-results">
          <span>GF(2⁸) · Left & right inverse <strong>✓ 2/2</strong></span>
          <span>GF(2¹²⁸) · Left & right inverse <strong>✓ 2/2</strong></span>
        </div>
        <p className="ownership-note">Four concrete Lean matrix-product identities accepted. A separate Python model checked every one-bit basis vector in both directions.</p>
      </ScientificPanel>}
      {section.id==='independent-verification'&&<ScientificPanel title="Reconstructed address fixtures">
        <div className="ownership-fixtures">{data.fixtures.map((f,i)=><div key={f.name}><div className="ownership-fixture-heading"><strong>{i+1}. {f.name}</strong><span className="ownership-pass">66/66 rounds · 5/5 checks</span></div><code>{f.address}</code></div>)}</div>
        <p className="ownership-note">All three are deliberately public synthetic inputs, not real wallet secrets. The reference run and the reported workstation run produced identical address byte strings.</p>
      </ScientificPanel>}
    </div>)}
    <div id="ownership-evidence" className="publication-section-anchor" tabIndex={-1}>
      <ScientificPanel title="Evidence and verification">
        <div className="ownership-table-wrap"><table className="ownership-stage-table"><thead><tr><th>Stage</th><th>Method</th><th>Outcome</th><th>Evidence</th></tr></thead><tbody>{data.stages.map(s=><tr key={s.id}><th>{s.id}<small>{s.name}</small></th><td>{s.method}</td><td className="ownership-pass">{s.result}</td><td>{s.detail}</td></tr>)}</tbody></table></div>
        <p className="ownership-note">The original workstation archive matched its recorded SHA-256 fingerprint, all 48 recorded checksums matched and every reference trace row agreed. The original workstation ZIP and all 61 individual files are preserved in the complete evidence package.</p>
        <div className="ownership-source-rev"><strong>Original upstream Git commit</strong><code>{data.commit}</code><a href={data.refs[0].url} target="_blank" rel="noreferrer">View pinned source ↗</a></div>
        {data.sourceFingerprints.map(f=><EvidenceFingerprint key={f.name} label={f.name+' — original SHA-256 fingerprint'} sha256={f.sha256}/>)}
      </ScientificPanel>
      <ScientificPanel title="Evidence and downloads">
        <FileDownload label="Research paper — v1.0.0" file={evidence.paper}/>
        <FileDownload label="Complete research evidence" file={evidence.archive}/>
        <FileDownload label="Evidence manifest" file={evidence.index}/>
        <FileDownload label="Workstation integrity audit" file={evidence.audit}/>
        <EvidenceFingerprint label="Original workstation ZIP — SHA-256 fingerprint (included in complete package)" sha256={evidence.original_archive.sha256}/>
        <p className="ownership-note">Reproduce the original check using the pinned upstream source and Lean 4.37.1: <code>lean Ownership.lean</code>. The evidence archive includes the workstation Lean files and execution transcripts, the independent Python reconstruction, production fingerprints and fixture traces. The listed SHA-256 fingerprints identify the exact files for independent verification.</p>
      </ScientificPanel>
    </div>
    <div id="ownership-terminology" className="publication-section-anchor" tabIndex={-1}>
      <ScientificPanel title="Technical terminology and references">
        {[
          ['Lean','An interactive theorem prover; its kernel checks formal proofs against stated definitions and assumptions.'],
          ['Ownership witness','A private computational record satisfying the fixed capacity, round-transition and target-address conditions.'],
          ['Capacity','The fixed part of the initial state, derived here from the ADDRFIX_ domain-separation tag.'],
          ['MDS mixing','The initial linear mixing of the four tower-field elements. Its two-sided inverse is central to the abstract proof.'],
          ['Foundational axioms','Standard logical foundations reported by Lean. They are distinct from concrete cryptographic hypotheses.'],
        ].map(([term,definition])=><ScientificTerm term={term} definition={definition} key={term}/>)}
        <div className="ownership-reference-list">{data.refs.map(r=><a key={r.url} href={r.url} target="_blank" rel="noreferrer">{r.label} ↗</a>)}</div>
      </ScientificPanel>
    </div>
    <p className="ownership-note ownership-scope">{data.scopeDisclaimer}</p>
  </article>
}
