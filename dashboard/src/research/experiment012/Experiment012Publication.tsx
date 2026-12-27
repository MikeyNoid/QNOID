import PackageFingerprint from '../components/PackageFingerprint'
import ResearchMethodLabel from '../components/ResearchMethodLabel'
import EvidencePackageDownload from '../components/EvidencePackageDownload'
import PublicationNavigation from '../components/PublicationNavigation'
import Experiment012Evidence from './Experiment012Evidence'
import {
  PublicationHeader,
  ScientificMetrics,
  DualLayerSection,
  ScientificPanel,
  ScientificTerm,
} from '../components/ScientificPublication'

import ScientificCharts from '../components/ScientificCharts'

import comparison from './comparison.json'
import publication from './publication.json'

const percent = (value: number) =>
  `${(value * 100).toFixed(3)}%`

const averages = comparison.group_average_fidelity

const comparisons = [
  {
    label: 'Best versus worst',
    records: comparison.replication_comparisons.best_vs_worst,
  },
  {
    label: 'Best versus default',
    records: comparison.replication_comparisons.best_vs_default,
  },
  {
    label: 'Best versus native',
    records: comparison.replication_comparisons.best_vs_native,
  },
  {
    label: 'Best versus random mean',
    records: comparison.replication_comparisons.best_vs_random_mean,
  },
]

export default function Experiment012Publication() {
  return (
    <article className="science-publication" id="publication-top" tabIndex={-1}>
      <PublicationHeader
        identifier="QNOID LAB / EXPERIMENT 012"
        title="Calibration-aware quantum hardware selection"
        subtitle="Five-replication scientific investigation on IBM quantum hardware"
        backend="IBM Fez"
      />

      <ResearchMethodLabel publicationId="experiment-012-r1-r5" />

      <PackageFingerprint publicationId="experiment-012-r1-r5" />

      <PublicationNavigation
        sections={[
          { id: 'objective', title: '01 — Scientific objective' },
          { id: 'methodology', title: '02 — Experimental methodology' },
          { id: 'results', title: '03 — Experimental results' },
          { id: 'interactive-analysis', title: 'Interactive experimental analysis' },
          { id: 'statistical-analysis', title: '04 — Statistical analysis' },
          { id: 'limitations', title: '05 — Methodological limitations' },
          { id: 'conclusion', title: '06 — Scientific conclusion' },
          { id: 'verification', title: '07 — Evidence and verification' },
          { id: 'evidence', title: 'Scientific evidence and provenance' },
          { id: 'terminology', title: 'Scientific terminology' },
        ]}
      />

      <ScientificMetrics
        metrics={[
          {
            label: 'Quantum measurements',
            value: publication.measurements.toLocaleString('en-GB'),
          },
          {
            label: 'Executed quantum circuits',
            value: publication.circuits.toLocaleString('en-GB'),
          },
          {
            label: 'Independent replications',
            value: String(publication.replications),
          },
          {
            label: 'Best-group mean fidelity',
            value: percent(averages.best),
          },
        ]}
      />

      <div id="objective" className="publication-section-anchor" tabIndex={-1}>
      <DualLayerSection
        title="01 — Scientific objective"
        scientific={
          <p>
            Investigate the relationship between calibration-aware
            physical hardware selection and measured quantum-state
            fidelity across independent hardware replications.
            Compare SmartSelect's best-ranked group against native,
            default, random-control and worst-ranked selections.
          </p>
        }
        accessible={
          <p>
            Not every physical qubit performs equally well.
            This research investigates whether choosing suitable
            qubits and their connections can improve the quality
            of a quantum experiment.
          </p>
        }
      />
      </div>

      <div id="methodology" className="publication-section-anchor" tabIndex={-1}>
      <DualLayerSection
        title="02 — Experimental methodology"
        scientific={
          <>
            <p>
              Five separate hardware replications were performed
              on the {comparison.backend} quantum processor.
              Each replication comprised
              {' '}{comparison.circuits_per_replication} circuits
              with {comparison.shots_per_circuit.toLocaleString('en-GB')}
              {' '}shots per circuit.
            </p>
            <p>
              Nine experimental groups were evaluated per run:
              best, native, default, five random controls and worst.
              Group fidelity estimates and comparison intervals
              are retained in the preserved scientific dataset.
            </p>
          </>
        }
        accessible={
          <>
            <p>
              We repeated the investigation five times using a
              real IBM quantum computer, rather than relying
              exclusively on a computer simulation.
            </p>
            <p>
              Each run involved several different ways of
              selecting physical qubits. Repeating the experiment
              helps us understand whether the observed differences
              are consistent.
            </p>
          </>
        }
      />
      </div>

      <div id="results" className="publication-section-anchor" tabIndex={-1}>
      <DualLayerSection
        title="03 — Experimental results"
        scientific={
          <>
            <p>
              The descriptive mean fidelity of the best-ranked
              group was {percent(averages.best)}.
              Native selection achieved {percent(averages.native)},
              default selection {percent(averages.default)},
              random controls {percent(averages.random_controls)}
              {' '}and worst-ranked selection
              {' '}{percent(averages.worst)}.
            </p>
            <p>
              These values represent descriptive averages
              across separate hardware replications.
            </p>
          </>
        }
        accessible={
          <p>
            Our preferred hardware selection produced a quantum
            state with an average fidelity of
            {' '}{percent(averages.best)}, while the worst-ranked
            selection achieved {percent(averages.worst)}.
            IBM's native selection also performed very well.
            Fidelity measures how closely the resulting quantum
            state matches the intended state.
          </p>
        }
      />
      </div>

      <div id="interactive-analysis" className="publication-section-anchor" tabIndex={-1}>
      <ScientificPanel title="Interactive experimental analysis">
        <ScientificCharts data={comparison} />
      </ScientificPanel>
      </div>

      <div id="statistical-analysis" className="publication-section-anchor" tabIndex={-1}>
      <DualLayerSection
        title="04 — Statistical analysis"
        scientific={
          <>
            {comparisons.map(item => {
              const records = Object.values(item.records)
              const positive = records.filter(
                record => record.positive
              ).length

              return (
                <p key={item.label}>
                  <strong>{item.label}:</strong>
                  {' '}{positive}/{records.length}
                  {' '}replications demonstrated a statistically
                  significant positive difference.
                </p>
              )
            })}
            <p>
              The preserved comparison intervals and significance
              classifications are reported without conducting
              a new pooled significance test.
            </p>
          </>
        }
        accessible={
          <>
            <p>
              SmartSelect's preferred hardware consistently
              performed significantly better than its
              worst-ranked hardware.
            </p>
            <p>
              However, the experiments did not establish that
              SmartSelect consistently outperforms IBM's native
              or default selection. The advantage over the
              random-control mean was statistically significant
              in only one of the five runs.
            </p>
          </>
        }
      />
      </div>

      <div id="limitations" className="publication-section-anchor" tabIndex={-1}>
      <DualLayerSection
        title="05 — Methodological limitations"
        scientific={
          <>
            <p>
              The five hardware replications are treated separately.
              Group averages are descriptive and do not constitute
              pooled statistical inference.
            </p>
            <p>
              Results are specific to the tested processor,
              experimental workloads and hardware conditions.
              Universal performance across quantum processors
              has not been established.
            </p>
          </>
        }
        accessible={
          <>
            <p>
              These experiments provide useful evidence, but
              they do not prove that SmartSelect is always the
              best way to choose qubits.
            </p>
            <p>
              Other quantum computers, workloads and hardware
              conditions may produce different results.
              A non-significant difference also does not prove
              that two methods are equivalent.
            </p>
          </>
        }
      />
      </div>

      <div id="conclusion" className="publication-section-anchor" tabIndex={-1}>
      <DualLayerSection
        title="06 — Scientific conclusion"
        scientific={
          <p>
            The replicated evidence establishes a consistent
            statistically significant difference between the
            best-ranked and worst-ranked hardware selections.
            Consistent statistical superiority over native,
            default or random-control selection has not been
            established by this dataset.
          </p>
        }
        accessible={
          <p>
            Selecting suitable quantum hardware matters.
            Our results show that poor hardware choices can
            substantially reduce experimental quality.
            SmartSelect demonstrates useful hardware
            discrimination, but we have not proven that it
            consistently beats existing selection methods.
          </p>
        }
      />
      </div>

      <div id="verification" className="publication-section-anchor" tabIndex={-1}>
      <DualLayerSection
        title="07 — Evidence and verification"
        scientific={
          <>
            <p>
              This publication uses the preserved R1–R5 dataset.
              The separate original Experiment 012 hardware run
              is excluded from these replication averages.
            </p>
            <p>
              Publication source fingerprints were matched
              during installation. Result fingerprint references
              were consistent with the preserved evidence manifest.
              Raw evidence was not independently re-audited
              during dashboard installation.
            </p>
            <p>
              Blockchain anchoring has not yet been independently verified
              within this dashboard.
            </p>
          </>
        }
        accessible={
          <>
            <p>
              The dashboard displays results taken from our
              preserved scientific records, rather than
              invented or illustrative experimental figures.
            </p>
            <p>
              Digital fingerprints help us detect whether
              research files have changed. They do not,
              by themselves, prove that a scientific conclusion
              is correct.
            </p>
          </>
        }
      />
      </div>

      <div id="evidence" className="publication-section-anchor" tabIndex={-1}>
        <EvidencePackageDownload publicationId="experiment-012-r1-r5" />
      <Experiment012Evidence />
      </div>

      <div id="terminology" className="publication-section-anchor" tabIndex={-1}>
      <ScientificPanel title="Scientific terminology">
        <ScientificTerm
          term="Qubit"
          definition="The fundamental unit of quantum information, described by a quantum state rather than only a classical zero or one."
        />

        <ScientificTerm
          term="Quantum circuit"
          definition="An ordered arrangement of quantum operations and measurements used to perform a quantum computation or experiment."
        />

        <ScientificTerm
          term="Hardware calibration"
          definition="Characterisation of a quantum processor's physical behaviour, including operation errors and measurement performance."
        />

        <ScientificTerm
          term="Quantum-state fidelity"
          definition="A measure of similarity between quantum states. A fidelity of one indicates an exact match under the fidelity measure."
        />

        <ScientificTerm
          term="Shot"
          definition="One execution and measurement of a quantum circuit. Repeated shots provide experimental measurement statistics."
        />

        <ScientificTerm
          term="Confidence interval"
          definition="An interval calculated using a statistical procedure to express uncertainty around an estimate."
        />

        <ScientificTerm
          term="Statistical significance"
          definition="Evidence against a specified null hypothesis under a defined statistical procedure. It does not automatically establish practical importance."
        />

        <ScientificTerm
          term="Independent replication"
          definition="A separate repetition of an investigation used to assess the consistency of experimental findings."
        />

        <ScientificTerm
          term="Percentage point"
          definition="The absolute difference between two percentages. A change from 80 percent to 90 percent is an increase of 10 percentage points."
        />

        <ScientificTerm
          term="SHA-256 fingerprint"
          definition="A 256-bit cryptographic hash calculated from data. Comparing fingerprints can help establish whether file contents have changed."
        />
      </ScientificPanel>
      </div>
    </article>
  )
}