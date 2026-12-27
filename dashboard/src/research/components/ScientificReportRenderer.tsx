import type { ReactNode } from 'react'
import './PublicationRefinements.css'

function inlineText(text: string): ReactNode[] {
  return text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g)
    .map((part, index) => {
      if (part.startsWith('**') && part.endsWith('**')) {
        return <strong key={index}>{part.slice(2, -2)}</strong>
      }

      if (part.startsWith('`') && part.endsWith('`')) {
        return <code key={index}>{part.slice(1, -1)}</code>
      }

      return part
    })
}

function tableCells(line: string): string[] {
  return line.trim()
    .replace(/^\|/, '')
    .replace(/\|$/, '')
    .split('|')
    .map(cell => cell.trim())
}

function tableSeparator(line: string): boolean {
  return line.includes('|') &&
    tableCells(line).every(cell => /^:?-{3,}:?$/.test(cell))
}

export default function ScientificReportRenderer({
  markdown,
}: {
  markdown: string
}) {
  const lines = markdown.replace(/\r\n/g, '\n').split('\n')
  const blocks: ReactNode[] = []

  let index = 0

  while (index < lines.length) {
    const line = lines[index].trim()
    const key = index

    if (!line) {
      index++
      continue
    }

    const heading = line.match(/^(#{1,6})\s+(.+)$/)

    if (heading) {
      blocks.push(
        heading[1].length === 1
          ? <h3 key={key}>{inlineText(heading[2])}</h3>
          : <h4 key={key}>{inlineText(heading[2])}</h4>
      )

      index++
      continue
    }

    if (
      line.startsWith('|') &&
      index + 1 < lines.length &&
      tableSeparator(lines[index + 1])
    ) {
      const headers = tableCells(line)
      const rows: string[][] = []

      index += 2

      while (
        index < lines.length &&
        lines[index].trim().startsWith('|')
      ) {
        rows.push(tableCells(lines[index]))
        index++
      }

      blocks.push(
        <div className="report-table-scroll" key={key}>
          <table>
            <thead>
              <tr>
                {headers.map((cell, column) => (
                  <th key={column} scope="col">
                    {inlineText(cell)}
                  </th>
                ))}
              </tr>
            </thead>

            <tbody>
              {rows.map((row, rowIndex) => (
                <tr key={rowIndex}>
                  {row.map((cell, column) => (
                    <td key={column}>{inlineText(cell)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )

      continue
    }

    if (/^[-*]\s+/.test(line)) {
      const items: string[] = []

      while (
        index < lines.length &&
        /^[-*]\s+/.test(lines[index].trim())
      ) {
        items.push(
          lines[index].trim().replace(/^[-*]\s+/, '')
        )
        index++
      }

      blocks.push(
        <ul key={key}>
          {items.map((item, itemIndex) => (
            <li key={itemIndex}>{inlineText(item)}</li>
          ))}
        </ul>
      )

      continue
    }

    if (/^---+$/.test(line)) {
      blocks.push(<hr key={key} />)
      index++
      continue
    }

    blocks.push(<p key={key}>{inlineText(line)}</p>)
    index++
  }

  return (
    <div className="formatted-scientific-report">
      {blocks}
    </div>
  )
}