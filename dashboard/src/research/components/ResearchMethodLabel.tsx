import packages from './evidence-packages.json'

const colours: Record<string, string> = {
  'physical-hardware': '#73FEC4',
  'ideal-simulation': '#BBA5F5',
  'theoretical': '#91AAA2',
}

export default function ResearchMethodLabel({
  publicationId,
  nftSerial,
}: {
  publicationId?: string
  nftSerial?: number
}) {
  const entry = packages.find(item =>
    publicationId !== undefined
      ? item.publication_id === publicationId
      : item.nft_serial === nftSerial
  )

  if (!entry) {
    return null
  }

  const method = entry.research_method

  const colour = colours[method.kind] ?? '#91AAA2'

  const supportingHardware = 'supporting_hardware' in method ? method.supporting_hardware : undefined

  const label = (
    <span
      title={method.description}
      style={{
        display: 'inline-block',
        width: 'fit-content',
        maxWidth: '100%',
        boxSizing: 'border-box',
        color: colour,
        border: `1px solid ${colour}55`,
        borderRadius: 6,
        padding: '5px 10px',
        fontSize: 12,
        fontWeight: 600,
        lineHeight: 1.5,
        whiteSpace: 'normal',
      }}
    >
      {method.label}
      {method.backend && ` | ${method.backend}`}
    </span>
  )

  if (!supportingHardware) return label

  return (
    <span style={{ display: 'inline-flex', flexWrap: 'wrap', gap: 8, alignItems: 'center' }}>
      <span
        title={supportingHardware.description}
        style={{
          display: 'inline-block',
          width: 'fit-content',
          maxWidth: '100%',
          boxSizing: 'border-box',
          color: colours['physical-hardware'],
          border: '1px solid #73FEC455',
          background: '#73FEC410',
          borderRadius: 6,
          padding: '5px 10px',
          fontSize: 12,
          fontWeight: 600,
          lineHeight: 1.5,
          whiteSpace: 'normal',
        }}
      >
        {supportingHardware.label} | {supportingHardware.backend} (prior stage)
      </span>
      {label}
    </span>
  )
}
