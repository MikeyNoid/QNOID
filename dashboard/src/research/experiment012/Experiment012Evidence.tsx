import ScientificReportRenderer from '../components/ScientificReportRenderer'
import {
  ScientificPanel,
  EvidenceFingerprint,
} from '../components/ScientificPublication'

import comparison from './comparison.json'
import manifest from './manifest.json'
import publication from './publication.json'

import reportText from './scientific-report.md?raw'
import reportUrl from './scientific-report.md?url'
import comparisonUrl from './comparison.json?url'
import manifestUrl from './manifest.json?url'

import Experiment012Anchor from './Experiment012Anchor'
import './Experiment012Evidence.css'

const sourceFiles = [
  {
    title: 'Original scientific report',
    file: 'FIVE_RUN_SCIENTIFIC_REPORT.md',
    url: reportUrl,
    format: 'Markdown',
  },
  {
    title: 'Machine-readable experimental analysis',
    file: 'FIVE_RUN_COMPARISON.json',
    url: comparisonUrl,
    format: 'JSON',
  },
  {
    title: 'Evidence integrity manifest',
    file: 'MANIFEST.json',
    url: manifestUrl,
    format: 'JSON',
  },
]

export default function Experiment012Evidence() {
  return (
    <ScientificPanel title="Scientific evidence and provenance">
      <div className="experiment-evidence">
        <div className="experiment-evidence-intro">
          <p>
            Inspect the preserved publication sources,
            hardware execution references and cryptographic
            fingerprints supporting this research.
          </p>
          <p>
            These records describe the five-replication
            dataset only. The separate original Experiment
            012 hardware run is not included.
          </p>
        </div>

        <div className="experiment-evidence-metrics">
          <div>
            <strong>
              {publication.source_fingerprints_matched
                ? `${publication.sources.length}/${publication.sources.length}`
                : 'Pending'}
            </strong>
            <span>Source fingerprints matched</span>
          </div>

          <div>
            <strong>
              {publication.evidence_reference_consistency
                ? `${comparison.runs.length}/${comparison.runs.length}`
                : 'Pending'}
            </strong>
            <span>Evidence references matched</span>
          </div>

          <div>
            <strong>{manifest.records.length}</strong>
            <span>Evidence manifest records</span>
          </div>

          <div>
            <strong>{comparison.runs.length}</strong>
            <span>IBM hardware job records</span>
          </div>
        </div>

        <div className="experiment-evidence-status">
          <h3>Verification status</h3>

          <div>
            <span>Publication source fingerprints</span>
            <strong className="evidence-matched">
              {publication.source_fingerprints_matched
                ? 'Matched at installation'
                : 'Pending'}
            </strong>
          </div>

          <div>
            <span>Evidence manifest references</span>
            <strong className="evidence-matched">
              {publication.evidence_reference_consistency
                ? 'Matched at installation'
                : 'Pending'}
            </strong>
          </div>

          <div>
            <span>Raw measurement evidence</span>
            <strong>
              Not independently re-audited during installation
            </strong>
          </div>

          <div>
            <span>Parano1d blockchain anchoring</span>
            <strong className="evidence-matched">
              Wallet confirmed; automated QNOID verification planned
            </strong>
          </div>
        </div>

        <Experiment012Anchor />

        <div className="experiment-evidence-block">
          <h3>Original publication records</h3>

          {sourceFiles.map(item => (
            <a
              key={item.file}
              className="experiment-evidence-download"
              href={item.url}
              download={item.file}
            >
              <div>
                <strong>{item.title}</strong>
                <span>{item.file} / {item.format}</span>
              </div>
              <span className="evidence-download-label">
                Download
              </span>
            </a>
          ))}

          <details className="experiment-evidence-details">
            <summary>Read the original scientific report</summary>
            <ScientificReportRenderer markdown={reportText} />
          </details>
        </div>

        <div className="experiment-evidence-block">
          <h3>Publication source fingerprints</h3>

          {publication.sources.map(item => (
            <EvidenceFingerprint
              key={item.original}
              label={item.original}
              sha256={item.sha256}
            />
          ))}
        </div>

        <div className="experiment-evidence-block">
          <h3>IBM Quantum hardware execution records</h3>

          <div className="science-table-scroll">
            <table className="science-chart-table">
              <thead>
                <tr>
                  <th>Replication</th>
                  <th>IBM job identifier</th>
                  <th>Backend</th>
                  <th>Measurements</th>
                </tr>
              </thead>

              <tbody>
                {comparison.runs.map(run => (
                  <tr key={run.replication}>
                    <td>{run.replication}</td>
                    <td><code>{run.job_id}</code></td>
                    <td>{run.backend}</td>
                    <td>
                      {run.total_shots.toLocaleString('en-GB')}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <p className="science-chart-note">
            These identifiers originate from the preserved
            scientific comparison records. Live IBM job
            authentication is not performed by this dashboard.
          </p>
        </div>

        <div className="experiment-evidence-block">
          <h3>Original evidence manifest</h3>

          {comparison.runs.map(run => (
            <details
              key={run.replication}
              className="experiment-evidence-details"
            >
              <summary>
                {run.replication} — preserved evidence records
              </summary>

              {manifest.records
                .filter(record =>
                  record.replication === run.replication
                )
                .map(record => (
                  <div key={record.file}>
                    <EvidenceFingerprint
                      label={`${record.replication}/${record.file}`}
                      sha256={record.sha256}
                    />
                    <p className="science-chart-note">
                      Recorded file size:
                      {' '}{record.bytes.toLocaleString('en-GB')}
                      {' '}bytes
                    </p>
                  </div>
                ))}
            </details>
          ))}

          <p className="science-chart-note">
            The manifest provides recorded fingerprints and
            file sizes. Original raw measurement files are
            preserved separately and are not bundled into
            this dashboard publication.
          </p>
        </div>

        <div className="experiment-evidence-notice">
          <strong>Understanding evidence integrity</strong>
          <p>
            A matching cryptographic fingerprint supports
            file integrity. It does not independently prove
            scientific correctness, hardware authenticity
            or blockchain anchoring.
          </p>
        </div>
      </div>
    </ScientificPanel>
  )
}