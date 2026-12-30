import CopyableFingerprint from '../components/CopyableFingerprint'
import { EvidenceFingerprint } from '../components/ScientificPublication'
import anchor from '../../../public/evidence/qsmartselect-f11-nft004/NFT004_ANCHOR_RECORD.json'
import { nft004Base as base, nft004Index as index, nft004Inventory as inventory } from '../../verification/verifyNFT004'
import '../experiment012/Experiment012Evidence.css'

export default function QSmartSelectAnchor() {
  return <div className="experiment-evidence-block experiment-anchor">
    <h3>Parano1d scientific evidence anchor · NFT 004</h3>
    <div className="experiment-anchor-summary">
      <img src={base + 'QNOID_QSmartSelect_F11_Comparative_v1.0.2.png'} alt="QNOID Scientific Evidence Series NFT 004 — F11 hardware optimisation" loading="lazy"/>
      <div><h3>{anchor.collection}</h3><p>{anchor.title}</p>
        <p className="anchor-confirmed">Confirmed by the QNOID wallet</p>
        <dl><dt>Collection serial</dt><dd>4</dd>
          <dt>Confirmation block</dt><dd>441,960</dd>
          <dt>Canonical verification (wallet)</dt><dd>PASS</dd>
          <dt>Merkle verification (wallet)</dt><dd>PASS</dd>
          <dt>Research scope</dt><dd>176,000 measurements · 89 unique evidence fingerprints</dd></dl>
      </div>
    </div>
    <dl className="experiment-anchor-identifiers">
      <dt>Collection ID</dt><dd><CopyableFingerprint value={anchor.collection_id}/></dd>
      <dt>Transaction ID</dt><dd><CopyableFingerprint value={anchor.transaction_id}/></dd>
      <dt>Wallet metadata hash</dt><dd><CopyableFingerprint value={anchor.wallet_metadata_hash}/></dd>
    </dl>
    <EvidenceFingerprint label="Anchored scientific evidence commitment — SHA-256 fingerprint" sha256={index.commitment.sha256}/>
    <p>All three comparisons, the original IBM Heron job evidence, integration sources and final NFT artwork are covered by one SHA-256 commitment. The original research ZIP is reused without duplication.</p>
    {Object.entries(index).map(([key,file]) => <div key={key}>
      <a className="experiment-evidence-download" href={base+file.path} download={file.path}><strong>{({commitment:'Download original evidence commitment',receipt:'Download original wallet receipt',anchor:'Download preserved anchor record',patch:'Download artwork alignment patch'})[key as keyof typeof index]}</strong><span>{file.path}</span></a>
      {key !== 'commitment' && <EvidenceFingerprint label={file.path + ' — SHA-256 fingerprint'} sha256={file.sha256}/>}
    </div>)}
    <details className="experiment-evidence-details"><summary>All 89 committed evidence fingerprints</summary>
      <p>Copy any SHA-256 fingerprint into Verification. The NFT commitment checks the combined evidence, including the published ZIP and artwork.</p>
      {inventory.map(file => <div key={file.sha256} className="science-fingerprint"><strong>{file.canonical.path ?? file.canonical.archive_path + ' / ' + file.canonical.member}</strong>
        <EvidenceFingerprint label="SHA-256 fingerprint" sha256={file.sha256}/></div>)}
    </details>
    <div className="experiment-evidence-notice"><strong>Evidence integrity, not proof of scientific correctness</strong><p>{anchor.limitation} The exact metadata preimage has not been independently verified.</p></div>
  </div>
}
