import CopyableFingerprint from './CopyableFingerprint'
import type { ReactNode } from 'react'
import './ScientificPublication.css'

export function PublicationHeader({
  identifier,
  title,
  subtitle,
  backend,
}: {
  identifier: string
  title: string
  subtitle: string
  backend: string
}) {
  return (
    <header className="science-publication-header">
      <div className="science-eyebrow">{identifier}</div>
      <h1>{title}</h1>
      <p>{subtitle}</p>
      <div className="science-tags">
        <span>Completed research</span>
        <span>{backend}</span>
      </div>
    </header>
  )
}

export function ScientificMetrics({
  metrics,
}: {
  metrics: { label: string; value: string }[]
}) {
  return (
    <div className="science-metrics">
      {metrics.map(metric => (
        <div className="science-metric" key={metric.label}>
          <strong>{metric.value}</strong>
          <span>{metric.label}</span>
        </div>
      ))}
    </div>
  )
}

export function DualLayerSection({
  title,
  scientific,
  accessible,
}: {
  title: string
  scientific: ReactNode
  accessible: ReactNode
}) {
  return (
    <section className="science-section">
      <h2>{title}</h2>
      <div className="science-dual-layer">
        <div className="science-technical">
          <h3>Scientific explanation</h3>
          <div>{scientific}</div>
        </div>
        <div className="science-accessible">
          <h3>In plain English</h3>
          <div>{accessible}</div>
        </div>
      </div>
    </section>
  )
}

export function ScientificPanel({
  title,
  children,
}: {
  title: string
  children: ReactNode
}) {
  return (
    <section className="science-section">
      <h2>{title}</h2>
      {children}
    </section>
  )
}

export function ScientificTerm({
  term,
  definition,
}: {
  term: string
  definition: string
}) {
  return (
    <details className="science-term">
      <summary>{term}</summary>
      <p>{definition}</p>
    </details>
  )
}

export function EvidenceFingerprint({
  label,
  sha256,
}: {
  label: string
  sha256: string
}) {
  return (
    <div className="science-fingerprint">
      <strong>{label}</strong>
      <CopyableFingerprint value={sha256} />
    </div>
  )
}