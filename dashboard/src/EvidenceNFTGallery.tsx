import PackageFingerprint from './research/components/PackageFingerprint'
import EvidencePackageDownload from './research/components/EvidencePackageDownload'
import ResearchMethodLabel from './research/components/ResearchMethodLabel'
import { useEffect, useRef, useState } from 'react'
import Experiment012Anchor from './research/experiment012/Experiment012Anchor'
import QuantumShieldComparativeAnchor from './research/quantumshield/baseline/QuantumShieldComparativeAnchor'
import QSmartSelectAnchor from './research/qsmartselect/QSmartSelectAnchor'
import F11ResearchAnchor from './research/quantumshield/f11/F11ResearchAnchor'
import './research/experiment012/Experiment012Evidence.css'
import './EvidenceNFTGallery.css'

const evidenceNFTs = [
  {
    serial: 1,
    title: 'Calibration-Aware Quantum Hardware Selection',
    reference: 'SmartSelect | Experiment 012 R1-R5',
    result: '225,000 quantum measurements',
    description: 'Five experimental replications on quantum hardware.',
    artwork: 'evidence/experiment-012-r1-r5/QNOID_Experiment_012_R1-R5.png',
    publication: 'experiment-012',
    block: '431,488',
    EvidencePanel: Experiment012Anchor,
  },
  {
    serial: 2,
    title: 'Reversible Elliptic Curve Arithmetic',
    reference: 'QuantumShield | Modulo 11',
    result: '17 mathematical milestones',
    description: 'Mathematical validation and ideal quantum simulation.',
    artwork: 'evidence/quantumshield-f11/QNOID_QuantumShield_F11.png',
    publication: 'quantumshield-f11',
    block: '433,150',
    EvidencePanel: F11ResearchAnchor,
  },
  {
    serial: 3,
    title: 'Comparative Blockchain Quantum Security',
    reference: 'QuantumShield | Comparative assessment v1.0',
    result: '3 blockchains · 8 evidence archives · 15 research files',
    description: 'Both research stages, informed by prior IBM Heron experiments.',
    artwork: 'evidence/quantumshield-comparative-nft003/QNOID_QuantumShield_Comparative.png',
    publication: 'quantumshield-baseline',
    block: '441,593',
    EvidencePanel: QuantumShieldComparativeAnchor,
  },
  {
    serial: 4,
    title: 'Calibration-aware F11 Hardware Optimisation',
    reference: 'QSmartSelect + QuantumShield | QS-HERON-053A–053F',
    result: '176,000 measurements · +19.37 percentage points',
    description: 'Three comparative hardware trials on IBM Heron.',
    artwork: 'evidence/qsmartselect-f11-nft004/QNOID_QSmartSelect_F11_Comparative_v1.0.2.png',
    publication: 'qsmartselect-f11-comparative',
    block: '441,960',
    EvidencePanel: QSmartSelectAnchor,
  },
]

export const evidenceNFTCount = evidenceNFTs.length

type Props = {
  onOpenResearch: (destination: string) => void
}

export default function EvidenceNFTGallery({ onOpenResearch }: Props) {
  const [selectedSerial, setSelectedSerial] = useState<number | null>(null)
  const detailHeading = useRef<HTMLHeadingElement>(null)
  const selected = evidenceNFTs.find(nft => nft.serial === selectedSerial)

  useEffect(() => {
    if (selectedSerial !== null) {
      detailHeading.current?.focus()
    }
  }, [selectedSerial])

  function returnToGallery() {
    const previousSerial = selectedSerial
    setSelectedSerial(null)

    window.requestAnimationFrame(() => {
      document.getElementById(`evidence-nft-${previousSerial}`)?.focus()
    })
  }

  return (
    <>
      <section className="hero">
        <div className="eyebrow">PARANO1D SCIENTIFIC EVIDENCE</div>
        <h1>Evidence NFTs</h1>
        <p>
          QNOID Scientific Evidence Series. Explore the original
          scientific evidence NFTs and their associated research.
        </p>

        <h2 style={{ marginTop: 24, marginBottom: 14 }}>
          Safeguarding Scientific Integrity
        </h2>

        <p style={{ maxWidth: '100%' }}>
          Every scientific evidence NFT is associated with a SHA-256
          cryptographic commitment to the original research. The
          Parano1d blockchain record provides a tamper-evident reference
          against which preserved scientific evidence can be checked.
        </p>

        <p style={{ maxWidth: '100%' }}>
          <strong style={{ color: '#73FEC4' }}>
            Fingerprints match:
          </strong>{' '}
          The evidence matches the committed record.
        </p>

        <p style={{ maxWidth: '100%' }}>
          <strong style={{ color: '#F87171' }}>
            Fingerprints do not match:
          </strong>{' '}
          Evidence integrity verification fails. The affected evidence
          must not be accepted as validated.
        </p>

        <p className="muted" style={{ maxWidth: '100%', fontSize: 12 }}>
          Cryptographic integrity does not independently establish
          scientific correctness or authenticate the original source
          of the research. Blockchain confirmation is reported by the
          QNOID wallet and is not independently authenticated by
          this dashboard.
        </p>
      </section>

      {!selected && (
        <>
          <div className="section-heading">
            <h2>Scientific Evidence Collection</h2>
            <span className="muted">{evidenceNFTs.length} NFTs</span>
          </div>

          <div className="evidence-nft-gallery">
            {evidenceNFTs.map(nft => (
              <button
                type="button"
                id={`evidence-nft-${nft.serial}`}
                className="panel evidence-nft-card"
                key={nft.serial}
                onClick={() => setSelectedSerial(nft.serial)}
              >
                <h3>{nft.title}</h3>
                <ResearchMethodLabel nftSerial={nft.serial} />
                <span className="evidence-nft-reference">
                  {nft.reference}
                </span>

                <img
                  src={`${import.meta.env.BASE_URL}${nft.artwork}`}
                  alt={`Original QNOID NFT ${nft.serial}: ${nft.title}`}
                  loading="lazy"
                  width={2048}
                  height={2048}
                />

                <div className="evidence-nft-meta">
                  <span>NFT {String(nft.serial).padStart(3, '0')}</span>
                  <span>Block {nft.block}</span>
                </div>

                <strong className="evidence-nft-result">{nft.result}</strong>
                <p>{nft.description}</p>
                <span className="evidence-nft-status">
                  Evidence integrity anchored · Mint confirmed by wallet
                </span>
                <span className="explore">
                  View NFT, research and evidence &rarr;
                </span>
              </button>
            ))}
          </div>
        </>
      )}

      {selected && (
        <>
          <div className="experiment-publication-navigation">
            <button type="button" onClick={returnToGallery}>
              &larr; Back to Evidence NFTs
            </button>
          </div>

          <section className="panel evidence-nft-detail">
            <h2 ref={detailHeading} tabIndex={-1}>{selected.title}</h2>
            <p>{selected.reference}</p>
            <ResearchMethodLabel nftSerial={selected.serial} />

            <button
              type="button"
              className="evidence-explore"
              onClick={() => onOpenResearch(selected.publication)}
            >
              View full scientific publication &rarr;
            </button>

            <PackageFingerprint nftSerial={selected.serial} />

            <selected.EvidencePanel />

            <EvidencePackageDownload nftSerial={selected.serial} showAnchorStatus={selected.serial !== 3 && selected.serial !== 4} showFingerprintDownload={selected.serial !== 3 && selected.serial !== 4} />
          </section>
        </>
      )}

      <p className="muted evidence-nft-limitation">
        NFTs record scientific evidence commitments. Blockchain anchoring
        does not independently establish scientific correctness.
      </p>
    </>
  )
}
