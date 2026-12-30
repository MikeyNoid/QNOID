import ResearchMethodLabel from './ResearchMethodLabel'
import packages from './evidence-packages.json'
import {
  ScientificPanel,
  EvidenceFingerprint,
} from './ScientificPublication'
import '../experiment012/Experiment012Evidence.css'

export default function EvidencePackageDownload({
  publicationId,
  nftSerial,
  showAnchorStatus = true,
  showFingerprintDownload = true,
  limitationOverride,
}: {
  publicationId?: string
  nftSerial?: number
  showAnchorStatus?: boolean
  showFingerprintDownload?: boolean
  limitationOverride?: string
}) {
  const evidence = packages.find(
    entry => publicationId !== undefined
      ? entry.publication_id === publicationId
      : entry.nft_serial === nftSerial
  )

  if (!evidence) {
    return null
  }

  return (
    <ScientificPanel title="Complete scientific evidence package">
      <div className="experiment-evidence">
        <div className="experiment-evidence-block">
          <ResearchMethodLabel publicationId={evidence.publication_id} />
          <p className="experiment-evidence-intro">
            {evidence.description}
          </p>

          <div className="experiment-evidence-status">
            <div>
              <span>Package version</span>
              <strong>{evidence.version}</strong>
            </div>
            <div>
              <span>Archive contents</span>
              <strong>{evidence.archive_members} files</strong>
            </div>
            {showAnchorStatus && <div>
              <span>Original NFT evidence</span>
              <strong>
                {evidence.nft_serial === null
                  ? 'Not NFT-anchored'
                  : `NFT ${String(evidence.nft_serial).padStart(3, '0')} | ${evidence.original_payload_count} committed files`}
              </strong>
            </div>}
          </div>

          <h3>Package contents</h3>

          <div className="formatted-scientific-report">
            <ul>
              {evidence.contents.map(item => (
                <li key={item}>{item}</li>
              ))}
            </ul>
          </div>

          <a
            className="experiment-evidence-download"
            href={evidence.download_url}
            download={evidence.filename}
          >
            <div>
              <strong>Download complete evidence package</strong>
              <span>{evidence.filename}</span>
              <span>
                ZIP | {(evidence.bytes / 1024).toFixed(1)} KiB
              </span>
            </div>
            <span className="evidence-download-label">
              Download ZIP
            </span>
          </a>

          {showFingerprintDownload && <a
            className="experiment-evidence-download"
            href={evidence.fingerprint_url}
            download={evidence.filename + '.sha256'}
          >
            <div>
              <strong>Package SHA-256 fingerprint</strong>
              <span>{evidence.filename}.sha256</span>
            </div>
            <span className="evidence-download-label">
              Download
            </span>
          </a>}

          <EvidenceFingerprint
            label={showFingerprintDownload ? "Complete ZIP package SHA-256" : "Complete evidence package — SHA-256 Fingerprint"}
            sha256={evidence.sha256}
          />

          <div className="experiment-evidence-notice">
            <strong>Scientific verification scope</strong>
            <p>{limitationOverride ?? evidence.limitation}</p>
            {evidence.nft_serial === 3 && <p>This download is the original v1.0 assessment package. NFT 003 additionally commits to the baseline, earlier research sources and supplemental evidence. Verify the NFT commitment for the full combined record.</p>}
            {evidence.nft_serial === 4 && <p>This download is the unchanged consolidated hardware evidence package. The NFT commitment also covers the artwork and its configuration. Use the NFT commitment fingerprint to verify the complete record.</p>}
            {evidence.nft_serial !== null && evidence.nft_serial !== 3 && evidence.nft_serial !== 4 && (
              <p>
                Original NFT-committed files are preserved
                byte-for-byte. Supplementary documentation
                is separately identified in the package manifest.
                Independent blockchain authentication is separate
                from file integrity verification.
              </p>
            )}
          </div>
        </div>
      </div>
    </ScientificPanel>
  )
}
