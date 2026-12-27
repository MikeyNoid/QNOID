import packages from './evidence-packages.json'
import { EvidenceFingerprint } from './ScientificPublication'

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

  return (
    <section className="qnoid-package-fingerprint">
      <h2>Research package fingerprint</h2>

      <p>
        Copy this fingerprint into the Verification page
        to check the complete research package.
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
