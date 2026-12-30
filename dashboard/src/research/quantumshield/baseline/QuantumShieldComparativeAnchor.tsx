import CopyableFingerprint from '../../components/CopyableFingerprint'
import { EvidenceFingerprint } from '../../components/ScientificPublication'
import anchor from '../../../../public/evidence/quantumshield-comparative-nft003/NFT003_ANCHOR_RECORD.json'
import { nft003Base as base, nft003Index as index, nft003Inventory as inventory } from '../../../verification/verifyNFT003'
import '../../experiment012/Experiment012Evidence.css'

export default function QuantumShieldComparativeAnchor() {
  return <div className="experiment-evidence-block experiment-anchor">
    <h3>Parano1d scientific evidence anchor · NFT 003</h3>
    <div className="experiment-anchor-summary">
      <img src={base + 'QNOID_QuantumShield_Comparative.png'} alt="QNOID Scientific Evidence Series NFT 003 — Comparative Blockchain Quantum Security" loading="lazy"/>
      <div><h3>{anchor.collection}</h3><p>{anchor.title}</p>
        <p className="anchor-confirmed">Confirmed by the QNOID wallet</p>
        <dl><dt>Collection serial</dt><dd>3</dd>
          <dt>Confirmation block</dt><dd>441,593</dd>
          <dt>Canonical verification (wallet)</dt><dd>PASS</dd>
          <dt>Merkle verification (wallet)</dt><dd>PASS</dd>
          <dt>Research scope</dt><dd>Both stages · 83 unique evidence fingerprints</dd></dl>
      </div>
    </div>
    <dl className="experiment-anchor-identifiers">
      <dt>Collection ID</dt><dd><CopyableFingerprint value={anchor.collection_id}/></dd>
      <dt>Transaction ID</dt><dd><CopyableFingerprint value={anchor.transaction_id}/></dd>
      <dt>Wallet metadata hash</dt><dd><CopyableFingerprint value={anchor.wallet_metadata_hash}/></dd>
    </dl>
    <EvidenceFingerprint label="Anchored scientific evidence commitment" sha256={index.commitment.sha256}/>
    <p>Both research stages, the original IBM Heron evidence and NFT artwork are covered by one SHA-256 commitment. Existing published files are referenced rather than uploaded again. The supplemental ZIP contains only previously unpublished distinct evidence and the artwork configuration.</p>
    {Object.entries(index).map(([key,file]) => <div key={key}>
      <a className="experiment-evidence-download" href={base+file.path} download={file.path}><strong>{({commitment:'Download original evidence commitment',supplement:'Download supplemental evidence ZIP',receipt:'Download original wallet receipt',anchor:'Download preserved anchor record'})[key as keyof typeof index]}</strong><span>{file.path}</span></a>
      {key !== 'commitment' && <EvidenceFingerprint label={file.path + ' — SHA-256 fingerprint'} sha256={file.sha256}/>}
    </div>)}
    <details className="experiment-evidence-details"><summary>All 83 committed evidence fingerprints</summary>
      <p>Copy any SHA-256 fingerprint into the Verification page to check the underlying evidence. Existing archives and pinned GitHub source files are reused.</p>
      {inventory.map(file => <div key={file.sha256} className="science-fingerprint"><strong>{file.canonical.path ?? file.canonical.archive_path + ' / ' + file.canonical.member}</strong>
        <EvidenceFingerprint label="SHA-256 fingerprint" sha256={file.sha256}/></div>)}
    </details>
    <div className="experiment-evidence-notice"><strong>Evidence integrity, not proof of scientific correctness</strong><p>{anchor.limitation} The exact metadata preimage has not been independently verified.</p></div>
  </div>
}
