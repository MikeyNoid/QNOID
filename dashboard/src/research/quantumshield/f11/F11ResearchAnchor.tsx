import { EvidenceFingerprint } from '../../components/ScientificPublication'

const anchor = {
  "schema": "qnoid-scientific-anchor-record-v1",
  "network": "Parano1d",
  "collection": "QNOID Scientific Evidence Series",
  "collection_id": "14570e7c7bae7a3e1d50475946e62e046478e0055e4989d828987d8f65f7cfae",
  "serial": 2,
  "experiment": "QuantumShield-F11",
  "transaction_id": "8a7c5efabdeb9f454f239187725d036e4f5b044846999c0cf9637f333d74796a",
  "block_height": 433150,
  "transaction_position": "2/2",
  "wallet_metadata_hash": "adb5201bea80ec7ecf2c41f8e62bfd5e038d5482cf103159544439e793446996",
  "evidence_commitment_sha256": "c32cc0aabfa45d8d3d51fd6c98aa2db2878d6d7d266e75189a78f7f8f31666ef",
  "receipt": {
    "file": "NFT002_RECEIPT.hex",
    "decoded_payload_bytes": 2428,
    "hex_file_sha256": "e875bfec15e6a01ef95b408eb2c3c0720c443f58ed0ef887863b47baef7687f2",
    "merkle_verification": "PASS",
    "canonical_verification": "PASS",
    "verification_basis": "User wallet confirmation",
    "decoded_binary_sha256": "0664828180aae44ea7ed9f874048fdef5052b1e350207a7ed2612b90ee9810f8",
    "local_identifier_cross_check": "PASS",
    "independent_cryptographic_verification": "NOT PERFORMED"
  },
  "scientific_evidence": {
    "mathematical_milestones": 17,
    "field_modulus": 11,
    "group_order": 7,
    "validation_method": "Mathematical validation and ideal simulation",
    "hardware_jobs_submitted": 0,
    "physical_quantum_measurements": 0,
    "payload_files": 34
  },
  "fees_noid": {
    "collection_creation": 0.0,
    "nft_minting": 0.0098,
    "combined": 0.0098
  },
  "publication_url": "https://qnoid.org/research/quantumshield/f11/",
  "publication_status_at_anchoring": "Live",
  "limitation": "Records the scientific evidence commitment associated with NFT002. Blockchain anchoring does not establish scientific correctness. No physical quantum hardware execution or full ECDLP recovery was demonstrated. The exact metadata preimage has not been independently verified against the wallet metadata hash.",
  "metadata_verification": {
    "description_commitment_fingerprint": "Confirmed by user before minting",
    "wallet_metadata_hash_in_receipt": "MATCH",
    "independent_metadata_preimage_verification": "NOT PERFORMED"
  }
}

const base = `${import.meta.env.BASE_URL}evidence/quantumshield-f11/`

const downloads = [
  ['Scientific evidence commitment', 'EVIDENCE_COMMITMENT.json'],
  ['Blockchain anchor record', 'NFT002_ANCHOR_RECORD.json'],
  ['Original NFT artwork', 'QNOID_QuantumShield_F11.png'],
]

export default function F11ResearchAnchor() {
  return (
    <div className="experiment-evidence-block experiment-anchor">
      <h3>Parano1d scientific evidence anchor</h3>

      <div className="experiment-anchor-summary">
        <img
          src={`${base}QNOID_QuantumShield_F11.png`}
          alt="QNOID Scientific Evidence Series, QuantumShield F11"
          loading="lazy"
        />

        <div>
          <h3>{anchor.collection}</h3>
          <p>QNOID 002 - QuantumShield F11</p>
          <p className="anchor-confirmed">Confirmed by the QNOID wallet</p>

          <dl>
            <dt>Collection serial</dt>
            <dd>{anchor.serial}</dd>

            <dt>Confirmation block</dt>
            <dd>{anchor.block_height.toLocaleString('en-GB')}</dd>

            <dt>Canonical verification (wallet)</dt>
            <dd>{anchor.receipt.canonical_verification}</dd>

            <dt>Merkle verification (wallet)</dt>
            <dd>{anchor.receipt.merkle_verification}</dd>
          </dl>
        </div>
      </div>

      <dl className="experiment-anchor-identifiers">
        <dt>Collection ID</dt>
        <dd><code>{anchor.collection_id}</code></dd>

        <dt>Transaction ID</dt>
        <dd><code>{anchor.transaction_id}</code></dd>

        <dt>Wallet metadata hash</dt>
        <dd><code>{anchor.wallet_metadata_hash}</code></dd>
      </dl>

      <EvidenceFingerprint
        label="Anchored scientific evidence commitment"
        sha256={anchor.evidence_commitment_sha256}
      />

      <EvidenceFingerprint
        label="Preserved anchor record"
        sha256="e7bc10b77139b0692f70298c34a34b45df974f61c8e4f48dc1ed0f64fdb019fd"
      />

      <p className="science-chart-note">
        The commitment records fingerprints for 34 preserved files,
        covering 17 mathematical research milestones, reversible F11
        arithmetic, ideal simulation evidence and the original NFT artwork.
      </p>

      {downloads.map(([title, file]) => (
        <a
          key={file}
          className="experiment-evidence-download"
          href={`${base}${file}`}
          download={file}
        >
          <div>
            <strong>{title}</strong>
            <span>{file}</span>
          </div>
          <span className="evidence-download-label">Download</span>
        </a>
      ))}

      <div className="experiment-evidence-notice">
        <strong>What this blockchain record establishes</strong>
        <p>
          {anchor.limitation} Confirmation and receipt checks were
          reported by the QNOID wallet. This dashboard does not
          independently query or authenticate the blockchain. Automated receipt verification within QNOID is planned for a future release.
          The original receipt and complete scientific evidence archive
          remain separately preserved.
        </p>
      </div>
    </div>
  )
}