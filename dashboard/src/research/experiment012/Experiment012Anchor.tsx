import { EvidenceFingerprint } from '../components/ScientificPublication'

const anchor = {
    "schema":  "qnoid-scientific-anchor-record-v1",
    "network":  "Parano1d",
    "collection":  "QNOID Scientific Evidence Series",
    "collection_id":  "14570e7c7bae7a3e1d50475946e62e046478e0055e4989d828987d8f65f7cfae",
    "serial":  1,
    "experiment":  "012-R1-R5",
    "transaction_id":  "1841770c8b5c3053211cd8c42662c4a3da3671ebbfbb00fd1c39958413dccec8",
    "block_height":  431488,
    "transaction_position":  "2/2",
    "wallet_metadata_hash":  "01371f43c11c4768c7470f15280556164e508ddfddeb8e89bfb430f825973357",
    "evidence_commitment_sha256":  "4a6fd7a5e566bfe66bdb8f5ed5e8edce2cdbe313631b2031a1c20d77a5032013",
    "receipt":  {
                    "file":  "NFT001_MINT_RECEIPT.hex",
                    "decoded_payload_bytes":  2428,
                    "hex_file_sha256":  "627a6d6d5ed10e149d09873747709516fdd18737e48eaa1b1292d2ba55071edf",
                    "merkle_verification":  "PASS",
                    "canonical_verification":  "PASS",
                    "verification_basis":  "User wallet confirmation"
                },
    "scientific_evidence":  {
                                "replications":  5,
                                "circuits":  225,
                                "measurements":  225000,
                                "payload_files":  19
                            },
    "fees_noid":  {
                      "collection_creation":  0.009,
                      "nft_minting":  0.0098,
                      "combined":  0.0188
                  },
    "publication_url":  "https://qnoid.org/research/experiment-012-r1-r5",
    "publication_status_at_anchoring":  "Deployment pending",
    "limitation":  "Anchors evidence integrity, not scientific correctness or independently authenticated hardware origin."
}

const base = `${import.meta.env.BASE_URL}evidence/experiment-012-r1-r5/`

const downloads = [
  ['Scientific evidence commitment', 'EVIDENCE_COMMITMENT.json'],
  ['Blockchain anchor record', 'NFT001_ANCHOR_RECORD.json'],
  ['Original NFT artwork', 'QNOID_Experiment_012_R1-R5.png'],
]

export default function Experiment012Anchor() {
  return (
    <div className="experiment-evidence-block experiment-anchor">
      <h3>Parano1d scientific evidence anchor</h3>

      <div className="experiment-anchor-summary">
        <img
          src={`${base}QNOID_Experiment_012_R1-R5.png`}
          alt="QNOID Scientific Evidence Series, Experiment 012 R1-R5"
          loading="lazy"
        />

        <div>
          <h3>{anchor.collection}</h3>
          <p>QNOID 001 - Experiment 012 R1-R5</p>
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
        sha256="3f98f3c4a321d4fd65dbe74490966c406b2c9fd82bb0673fb87c2157b1de4ad4"
      />

      <p className="science-chart-note">
        The commitment records fingerprints for 19 preserved files,
        covering five replications, 225 circuits and 225,000 measurements,
        together with the associated scientific records and artwork.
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
          The original receipt and raw measurements remain separately
          preserved.
        </p>
      </div>
    </div>
  )
}