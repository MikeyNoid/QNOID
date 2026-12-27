import { useState } from 'react'
import evidence from './evidence.json'
import '../../components/ScientificCharts.css'

type Metric = 'qubits' | 'depth' | 'gates'

const metrics: { key: Metric; label: string }[] = [
  { key: 'qubits', label: 'Logical qubits' },
  { key: 'depth', label: 'Logical depth' },
  { key: 'gates', label: 'Logical gates' },
]

const comparisons = evidence.historical_resource_comparisons

const formatNumber = (value: number) =>
  value.toLocaleString('en-GB')

export default function F11ResourceCharts() {
  const [metric, setMetric] = useState<Metric>('gates')

  return (
    <section
      className="science-chart"
      aria-label="F17 and F11 logical resource comparison"
    >
      <h3>Comparative logical circuit resources</h3>

      <p className="science-chart-note">
        Select a resource metric to explore the differences
        between the earlier F17 implementation and the
        smaller F11 mathematical architecture.
      </p>

      <div
        className="science-chart-tabs"
        role="group"
        aria-label="Resource metric"
      >
        {metrics.map((item) => (
          <button
            key={item.key}
            type="button"
            className={metric === item.key ? 'active' : ''}
            aria-pressed={metric === item.key}
            onClick={() => setMetric(item.key)}
          >
            {item.label}
          </button>
        ))}
      </div>

      {comparisons.map((item) => {
        const reduction = item.reduction_percent[metric]

        return (
          <div
            className="science-bar-row"
            key={item.component}
          >
            <div className="science-bar-label">
              <span>{item.component}</span>
              <strong>{reduction.toFixed(2)}%</strong>
            </div>

            <div
              className="science-bar-track"
              role="img"
              aria-label={
                item.component + ': ' +
                reduction.toFixed(2) +
                ' percent resource reduction'
              }
            >
              <div
                className="science-bar-fill"
                style={{
                  width: `${reduction}%`,
                  background: '#73FEC4',
                }}
              />
            </div>

            <p className="science-chart-note">
              F17: {formatNumber(item.f17[metric])}
              {' | '}
              F11: {formatNumber(item.f11[metric])}
            </p>
          </div>
        )
      })}

      <details className="science-chart-details">
        <summary>Explore numerical resource data</summary>

        <div className="science-table-scroll">
          <table className="science-chart-table">
            <thead>
              <tr>
                <th scope="col">Component</th>
                <th scope="col">F17</th>
                <th scope="col">F11</th>
                <th scope="col">Reduction</th>
              </tr>
            </thead>

            <tbody>
              {comparisons.map((item) => (
                <tr key={item.component}>
                  <th scope="row">{item.component}</th>
                  <td>{formatNumber(item.f17[metric])}</td>
                  <td>{formatNumber(item.f11[metric])}</td>
                  <td>
                    {item.reduction_percent[metric].toFixed(2)}%
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </details>

      <div className="science-statistical-summary">
        Scalar multiplication uses 80 logical qubits,
        compared with 103 in the earlier F17 implementation.
        Logical depth and gate counts are also lower.
      </div>

      <p className="science-chart-note">
        Scientific limitation: F11 and F17 represent
        different mathematical problem sizes. These are
        logical resource comparisons, not equivalent-size
        optimisation benchmarks or measured physical
        quantum hardware performance.
      </p>

      <p className="science-chart-note">
        Evidence source: QS-HERON-052 consolidated
        mathematical evidence.
      </p>
    </section>
  )
}
