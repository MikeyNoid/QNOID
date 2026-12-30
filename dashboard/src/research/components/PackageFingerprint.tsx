import packages from './evidence-packages.json'
import './IntegrityAnchor.css'
import { EvidenceFingerprint } from './ScientificPublication'

const anchors = {
  1: { image: 'experiment-012-r1-r5/QNOID_Experiment_012_R1-R5.png', block: '431,488' },
  2: { image: 'quantumshield-f11/QNOID_QuantumShield_F11.png', block: '433,150' },
  3: { image: 'quantumshield-comparative-nft003/QNOID_QuantumShield_Comparative.png', block: '441,593' },
  4: { image: 'qsmartselect-f11-nft004/QNOID_QSmartSelect_F11_Comparative_v1.0.2.png', block: '441,960' },
} as const

export default function PackageFingerprint({
  publicationId,
  nftSerial,
}: {
  publicationId?: string
  nftSerial?: number
}) {
  const evidence = packages.find(item =>
    publicationId !== undefined
      ? item.publication_id === publicationId
      : item.nft_serial === nftSerial
  )

  if (!evidence) {
    return null
  }

  const anchor = evidence.nft_serial ? anchors[evidence.nft_serial as keyof typeof anchors] : undefined
  return (
    <section className="qnoid-package-fingerprint">
      {anchor && <div className="qnoid-integrity-anchor">
        <img src={import.meta.env.BASE_URL + 'evidence/' + anchor.image} alt={'QNOID Scientific Evidence NFT ' + evidence.nft_serial} width={100} height={100}/>
        <div>
          <strong>✓ Evidence integrity anchored on Parano1d</strong>
          <p>Scientific Evidence NFT {String(evidence.nft_serial).padStart(3, '0')} · Block {anchor.block} · Wallet-confirmed</p>
          <p>Compare the SHA-256 fingerprints below with the original evidence commitment to detect changes. Anchoring protects evidence integrity; it does not prove scientific correctness.</p>
        </div>
      </div>}
      <h2>Research package fingerprint</h2>

      <p>
        Copy this fingerprint into the Verification page
        to check the complete research package. {evidence.nft_serial === 3 && "Use the NFT commitment fingerprint to verify both research stages together."} {evidence.nft_serial === 4 && "Use the NFT commitment fingerprint to verify the full 89-record commitment, including artwork and package."}
      </p>

      <EvidenceFingerprint
        label="Complete research package SHA-256"
        sha256={evidence.sha256}
      />

      {evidence.nft_commitment_sha256 && (
        <EvidenceFingerprint
          label="NFT evidence commitment SHA-256"
          sha256={evidence.nft_commitment_sha256}
        />
      )}
    </section>
  )
}
