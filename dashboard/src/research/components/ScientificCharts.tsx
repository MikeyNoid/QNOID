import { useState } from 'react'
import './ScientificCharts.css'

export interface FidelityResult {
  fidelity: number
  lower: number
  upper: number
}

export interface ComparisonResult {
  difference: number
  lower: number
  upper: number
  positive: boolean
  negative: boolean
}

export interface ScientificRun {
  replication: string
  groups: Record<string, FidelityResult>
  random_mean: FidelityResult
  comparisons: Record<string, ComparisonResult>
}

export interface ScientificChartData {
  group_average_fidelity: Record<string, number>
  runs: ScientificRun[]
}

const groups = [
  { key: 'best', label: 'Best', colour: '#73FEC4' },
  { key: 'native', label: 'Native', colour: '#BBA5F5' },
  { key: 'default', label: 'Default', colour: '#91AAA2' },
  { key: 'random_controls', label: 'Random mean', colour: '#D4BA75' },
  { key: 'worst', label: 'Worst', colour: '#CE7979' },
]

const comparisons = [
  { key: 'best_vs_default', label: 'Best vs default' },
  { key: 'best_vs_native', label: 'Best vs native' },
  { key: 'best_vs_random_mean', label: 'Best vs random mean' },
  { key: 'best_vs_worst', label: 'Best vs worst' },
]

const percent = (value: number) =>
  `${(value * 100).toFixed(3)}%`

const points = (value: number) =>
  (value * 100).toFixed(3)

function groupResult(run: ScientificRun, key: string) {
  return key === 'random_controls'
    ? run.random_mean
    : run.groups[key]
}

export default function ScientificCharts({
  data,
}: {
  data: ScientificChartData
}) {
  const [view, setView] = useState('averages')
  const [runIndex, setRunIndex] = useState(0)
  const [comparison, setComparison] =
    useState('best_vs_default')
  const [showIntervals, setShowIntervals] = useState(true)

  const run = data.runs[runIndex]

  const comparisonRows = data.runs.map(item => ({
    replication: item.replication,
    ...item.comparisons[comparison],
  }))

  const minimum = Math.min(
    0,
    ...comparisonRows.map(item => item.lower)
  )

  const maximum = Math.max(
    0,
    ...comparisonRows.map(item => item.upper)
  )

  const axisMin = Math.floor(minimum * 20) / 20
  const axisMax = Math.max(
    axisMin + 0.05,
    Math.ceil(maximum * 20) / 20
  )

  const forestX = (value: number) =>
    100 + ((value - axisMin) / (axisMax - axisMin)) * 440

  return (
    <div className="science-chart">
      <div className="science-chart-tabs">
        {[
          ['averages', 'Average fidelity'],
          ['individual', 'Individual runs'],
          ['replications', 'Replication trends'],
          ['statistics', 'Statistical comparisons'],
        ].map(([key, label]) => (
          <button
            type="button"
            key={key}
            aria-pressed={view === key}
            className={view === key ? 'active' : ''}
            onClick={() => setView(key)}
          >
            {label}
          </button>
        ))}
      </div>

      {view === 'averages' && (
        <>
          <h3>Mean fidelity across replications</h3>
          {groups.map(group => (
            <div className="science-bar-row" key={group.key}>
              <div className="science-bar-label">
                <span>{group.label}</span>
                <strong>
                  {percent(data.group_average_fidelity[group.key])}
                </strong>
              </div>
              <div className="science-bar-track">
                <div
                  className="science-bar-fill"
                  style={{
                    width: percent(
                      data.group_average_fidelity[group.key]
                    ),
                    background: group.colour,
                  }}
                />
              </div>
            </div>
          ))}
          <p className="science-chart-note">
            Descriptive averages only. No pooled statistical
            significance claim is made.
          </p>
        </>
      )}

      {view === 'individual' && (
        <>
          <div className="science-chart-controls">
            <label>
              Hardware replication
              <select
                value={runIndex}
                onChange={event =>
                  setRunIndex(Number(event.target.value))
                }
              >
                {data.runs.map((item, index) => (
                  <option key={item.replication} value={index}>
                    {item.replication}
                  </option>
                ))}
              </select>
            </label>

            <label className="science-chart-checkbox">
              <input
                type="checkbox"
                checked={showIntervals}
                onChange={event =>
                  setShowIntervals(event.target.checked)
                }
              />
              Show confidence intervals
            </label>
          </div>

          {groups.map(group => {
            const result = groupResult(run, group.key)

            return (
              <div className="science-bar-row" key={group.key}>
                <div className="science-bar-label">
                  <span>{group.label}</span>
                  <strong>{percent(result.fidelity)}</strong>
                </div>

                <div className="science-bar-track">
                  <div
                    className="science-bar-fill"
                    style={{
                      width: percent(result.fidelity),
                      background: group.colour,
                    }}
                  />

                  {showIntervals && (
                    <div
                      className="science-bar-interval"
                      style={{
                        left: percent(result.lower),
                        width: percent(result.upper - result.lower),
                      }}
                    />
                  )}
                </div>

                {showIntervals && (
                  <div className="science-chart-note">
                    Reported interval: {percent(result.lower)}
                    {' to '}{percent(result.upper)}
                  </div>
                )}
              </div>
            )
          })}

          <details className="science-chart-details">
            <summary>All individual experimental groups</summary>
            <div className="science-table-scroll">
              <table className="science-chart-table">
                <thead>
                  <tr>
                    <th>Group</th>
                    <th>Fidelity</th>
                    <th>Lower bound</th>
                    <th>Upper bound</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(run.groups).map(([key, result]) => (
                    <tr key={key}>
                      <td>{key}</td>
                      <td>{percent(result.fidelity)}</td>
                      <td>{percent(result.lower)}</td>
                      <td>{percent(result.upper)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </details>
        </>
      )}

      {view === 'replications' && (
        <>
          <h3>Fidelity across independent hardware runs</h3>
          <svg
            className="science-chart-svg"
            viewBox="0 0 600 300"
            role="img"
            aria-label="Fidelity trends across hardware replications"
          >
            {[0, 25, 50, 75, 100].map(tick => (
              <g key={tick}>
                <line
                  x1="60"
                  x2="550"
                  y1={250 - tick * 2.2}
                  y2={250 - tick * 2.2}
                  stroke="#365448"
                />
                <text
                  x="48"
                  y={254 - tick * 2.2}
                  textAnchor="end"
                  fill="#91AAA2"
                  fontSize="12"
                >
                  {tick}%
                </text>
              </g>
            ))}

            {groups.map(group => (
              <g key={group.key}>
                <polyline
                  points={data.runs.map((item, index) =>
                    `${60 + index * 490 / Math.max(1, data.runs.length - 1)},${250 - groupResult(item, group.key).fidelity * 220}`
                  ).join(' ')}
                  fill="none"
                  stroke={group.colour}
                  strokeWidth="2.5"
                />

                {data.runs.map((item, index) => (
                  <circle
                    key={item.replication}
                    cx={60 + index * 490 / Math.max(1, data.runs.length - 1)}
                    cy={250 - groupResult(item, group.key).fidelity * 220}
                    r="4"
                    fill={group.colour}
                  >
                    <title>
                      {item.replication}: {group.label}
                      {' '}{percent(groupResult(item, group.key).fidelity)}
                    </title>
                  </circle>
                ))}
              </g>
            ))}

            {data.runs.map((item, index) => (
              <text
                key={item.replication}
                x={60 + index * 490 / Math.max(1, data.runs.length - 1)}
                y="275"
                textAnchor="middle"
                fill="#91AAA2"
                fontSize="12"
              >
                {item.replication}
              </text>
            ))}
          </svg>

          <div className="science-chart-legend">
            {groups.map(group => (
              <span key={group.key}>
                <i style={{ background: group.colour }} />
                {group.label}
              </span>
            ))}
          </div>

          <p className="science-chart-note">
            Connecting lines are visual guides between separate
            replications, not continuous measurements.
          </p>
        </>
      )}

      {view === 'statistics' && (
        <>
          <div className="science-chart-controls">
            <label>
              Statistical comparison
              <select
                value={comparison}
                onChange={event =>
                  setComparison(event.target.value)
                }
              >
                {comparisons.map(item => (
                  <option key={item.key} value={item.key}>
                    {item.label}
                  </option>
                ))}
              </select>
            </label>
          </div>

          <svg
            className="science-chart-svg"
            viewBox={`0 0 600 ${data.runs.length * 42 + 85}`}
            role="img"
            aria-label="Fidelity differences and confidence intervals"
          >
            <line
              x1={forestX(0)}
              x2={forestX(0)}
              y1="12"
              y2={data.runs.length * 42 + 15}
              stroke="#91AAA2"
              strokeDasharray="5 5"
            />

            {comparisonRows.map((item, index) => {
              const y = 30 + index * 42
              const colour = item.positive
                ? '#73FEC4'
                : item.negative
                  ? '#CE7979'
                  : '#91AAA2'

              return (
                <g key={item.replication}>
                  <text
                    x="20"
                    y={y + 4}
                    fill="#F0FEF7"
                    fontSize="13"
                  >
                    {item.replication}
                  </text>

                  <line
                    x1={forestX(item.lower)}
                    x2={forestX(item.upper)}
                    y1={y}
                    y2={y}
                    stroke={colour}
                    strokeWidth="2.5"
                  />

                  {[item.lower, item.upper].map((value, i) => (
                    <line
                      key={i}
                      x1={forestX(value)}
                      x2={forestX(value)}
                      y1={y - 5}
                      y2={y + 5}
                      stroke={colour}
                      strokeWidth="2"
                    />
                  ))}

                  <circle
                    cx={forestX(item.difference)}
                    cy={y}
                    r="5"
                    fill={colour}
                  >
                    <title>
                      {points(item.difference)} percentage points
                    </title>
                  </circle>
                </g>
              )
            })}

            {Array.from({ length: 5 }, (_, i) =>
              axisMin + (axisMax - axisMin) * i / 4
            ).map((tick, index) => (
              <text
                key={index}
                x={forestX(tick)}
                y={data.runs.length * 42 + 35}
                textAnchor="middle"
                fill="#91AAA2"
                fontSize="11"
              >
                {(tick * 100).toFixed(1)}
              </text>
            ))}

            <text
              x="320"
              y={data.runs.length * 42 + 60}
              textAnchor="middle"
              fill="#91AAA2"
              fontSize="12"
            >
              Fidelity difference (percentage points)
            </text>
          </svg>

          <div className="science-statistical-summary">
            {comparisonRows.filter(item => item.positive).length}
            /{data.runs.length} statistically significant
            positive comparisons
          </div>

          <div className="science-table-scroll">
            <table className="science-chart-table">
              <thead>
                <tr>
                  <th>Run</th>
                  <th>Difference (pp)</th>
                  <th>Lower (pp)</th>
                  <th>Upper (pp)</th>
                  <th>Interpretation</th>
                </tr>
              </thead>
              <tbody>
                {comparisonRows.map(item => (
                  <tr key={item.replication}>
                    <td>{item.replication}</td>
                    <td>{points(item.difference)}</td>
                    <td>{points(item.lower)}</td>
                    <td>{points(item.upper)}</td>
                    <td>
                      {item.positive
                        ? 'Significant positive'
                        : item.negative
                          ? 'Significant negative'
                          : 'Not significant'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <p className="science-chart-note">
            An interval crossing zero does not establish a
            statistically significant difference. Significance
            classifications are taken from the preserved analysis.
          </p>
        </>
      )}
    </div>
  )
}