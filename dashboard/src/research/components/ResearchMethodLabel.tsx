import packages from './evidence-packages.json'

const colours: Record<string, string> = {
  'physical-hardware': '#73FEC4',
  'ideal-simulation': '#BBA5F5',
  'theoretical': '#91AAA2',
  'formal-verification': '#73FEC4',
}

type ResearchMethod = {
  kind: string
  label: string
  backend: string | null
  description: string
  supporting_hardware?: { label: string; backend: string; description: string }
}

export default function ResearchMethodLabel({
  publicationId,
  nftSerial,
  method: explicitMethod,
}: {
  publicationId?: string
  nftSerial?: number
  method?: ResearchMethod
}) {
  const entry = packages.find(item =>
    publicationId !== undefined
      ? item.publication_id === publicationId
      : item.nft_serial === nftSerial
  )

  const method: ResearchMethod | undefined = explicitMethod ?? entry?.research_method
  if (!method) return null

  const colour = colours[method.kind] ?? '#91AAA2'

  const supportingHardware = method.supporting_hardware
  const isFezHardware = method.kind === 'physical-hardware' && (method.backend === 'ibm_fez' || method.backend === 'Heron · ibm_fez')
  const displayLabel = isFezHardware ? 'Real IBM Quantum Hardware' : method.label
  const displayBackend = isFezHardware ? 'Heron · ibm_fez' : method.backend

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
      {displayLabel}
      {displayBackend && ` | ${displayBackend}`}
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
