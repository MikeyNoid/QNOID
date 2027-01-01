import QnoidIcon from '../QnoidIcon'
import { CloudLiveBadge, useTraceStatus, cloudNumber, cloudDate } from '../CloudStatus'
import parano1dLogo from '../parano1d-logo.webp'
import OwnershipCard from '../research/parano1d/OwnershipCard'
import './Parano1dHub.css'

type Navigate = (destination: string) => void

export function Parano1dEntry({ onNavigate }: { onNavigate: Navigate }) {
  return <section className="parano1d-home-section">
    <div className="section-heading">
      <div><div className="eyebrow">THE PARANO1D ECOSYSTEM</div><h2>Parano1d Research &amp; Infrastructure</h2></div>
    </div>
    <button type="button" className="panel link-panel research-library-card parano1d-home-card" onClick={()=>onNavigate('parano1d')}>
      <span className="research-library-icon parano1d-logo-tile"><img src={parano1dLogo} alt="" /></span>
      <span className="research-library-content">
        <strong>Parano1d Research &amp; Infrastructure</strong>
        <span className="research-library-description">Independent blockchain research, historical archive and live recorder, NFT intelligence and community research requests.</span>
        <span className="explore">Explore Parano1d →</span>
      </span>
    </button>
    <div className="parano1d-home-links">
      <button className="panel link-panel parano1d-compact-card" type="button" onClick={()=>onNavigate('permanode')}><QnoidIcon name="compute" size={27}/><span><strong>Permanode</strong><small>Blockchain history &amp; live recorder</small></span><span className="compact-arrow" aria-hidden="true">→</span></button>
      <button className="panel link-panel parano1d-compact-card parano1d-mobile-trace" type="button" onClick={()=>onNavigate('trace')}><QnoidIcon name="trace" size={27}/><span><strong>QNOID Trace</strong><small>NFT collection &amp; wallet analysis</small></span><span className="compact-arrow" aria-hidden="true">→</span></button>
      <button className="panel link-panel parano1d-compact-card" type="button" onClick={()=>onNavigate('research-requests')}><QnoidIcon name="requests" size={27}/><span><strong>Community Research Requests</strong><small>Suggest a question for QNOID to investigate</small></span><span className="compact-arrow" aria-hidden="true">→</span></button>
    </div>
  </section>
}
function HubCard({ icon, status, title, text, action, onClick }: { icon:string; status:string; title:string; text:string; action:string; onClick:()=>void }) {
  return <button type="button" onClick={onClick} className="panel link-panel parano1d-service-card">
    <span className="parano1d-card-top"><span className="research-library-icon"><QnoidIcon name={icon} size={30}/></span><span className="product-status">{status}</span></span>
    <strong>{title}</strong>
    <span className="parano1d-service-description">{text}</span>
    <span className="explore">{action} →</span>
  </button>
}
export default function Parano1dHub({ onNavigate }: { onNavigate: Navigate }) {
  return <>
    <section className="hero parano1d-hub-hero">
      <div className="parano1d-hub-copy">
        <div className="eyebrow">PARANO1D ECOSYSTEM</div>
        <h1>Parano1d Research<br className="hub-title-break"/> <span>&amp; Infrastructure.</span></h1>
        <p>Independent blockchain investigation, verifiable data and developer tools built specifically for the Parano1d ecosystem.</p>
        <div className="hero-tags"><span>Formal verification</span><span>Blockchain history</span><span>Community research</span></div>
      </div>
      <img src={parano1dLogo} alt="Parano1d" className="parano1d-hub-logo"/>
    </section>
    <div className="section-heading"><div><div className="eyebrow">CHAIN DATA &amp; ANALYTICS</div><h2>Infrastructure</h2></div></div>
    <div className="parano1d-services-grid">
      <HubCard icon="compute" status="Cloud recording deployed" title="Permanode & blockchain history" text="Explore the recovered historical blockchain archive, additional live-recorded blocks, coverage milestones and reconciled evidence." action="View blockchain history" onClick={()=>onNavigate('permanode')}/>
      <HubCard icon="trace" status="Cloud automation deployed" title="QNOID Trace" text="Continuous NFT collection monitoring, wallet relationship research and verified historical evidence. Public interactive tools remain under integration." action="Explore QNOID Trace" onClick={()=>onNavigate('trace')}/>
    </div>
    <OwnershipCard heading="Independent blockchain research" onOpen={()=>onNavigate('ownership-proofs')}/>
    <div className="section-heading"><div><div className="eyebrow">COMMUNITY</div><h2>Research requests</h2></div></div>
    <button type="button" className="panel link-panel research-library-card community-hub-entry" onClick={()=>onNavigate('research-requests')}>
      <span className="research-library-icon"><QnoidIcon name="requests" size={36}/></span>
      <span className="research-library-content"><strong>What would you like us to investigate?</strong><span className="research-library-description">Suggest a question about Parano1d’s technology, blockchain data, NFTs or wider ecosystem. QNOID will assess what can be independently researched.</span><span className="explore">Submit a research request →</span></span>
    </button>
    <button type="button" onClick={()=>onNavigate('research')} className="qnoid-copy-button">Explore the complete Research Library →</button>
  </>
}

export function TraceOverview({ onNavigate }: { onNavigate: Navigate }) {
  const { status, error } = useTraceStatus()
  return <>
    <div className="experiment-publication-navigation"><button type="button" onClick={()=>onNavigate('parano1d')}>← Back to Parano1d</button></div>
    <section className="hero parano1d-hub-hero"><div><div className="eyebrow">PARANO1D / NFT COLLECTION INTELLIGENCE</div><h1>QNOID <span>Trace.</span></h1><p>Now operating on dedicated cloud infrastructure, continuously collecting and analysing Parano1d blockchain and NFT collection data for evidence-backed research.</p><div className="hero-tags"><CloudLiveBadge publishedUtc={status?.publishedUtc} error={error} label="LIVE · COLLECTION MONITORING" /><span>Automated intelligence</span><span>Evidence-backed analysis</span></div></div><span className="trace-hero-symbol"><QnoidIcon name="trace" size={110}/></span></section>
    <section className="panel cloud-data-panel">
      <h2>Live NFT collection intelligence</h2>
      {status ? <>
        <div className="cloud-metrics">
          <div className="cloud-metric"><strong>{cloudNumber(status.collectionCatalogue)}</strong><span>Collections monitored</span></div>
          <div className="cloud-metric cloud-lavender"><strong>{cloudNumber(status.advancedCollections)}</strong><span>Advanced collection studies</span></div>
          <div className="cloud-metric"><strong>{cloudNumber(status.basicCollections)}</strong><span>Basic collection profiles</span></div>
        </div>
        <p><strong className="cloud-scope">{status.archiveCoverage.bodyCoveragePercent.toFixed(4)}% verified body coverage</strong> within the recovered range from block {cloudNumber(status.archiveCoverage.startHeight)} to {cloudNumber(status.archiveCoverage.endHeight)}. {cloudNumber(status.archiveCoverage.unacceptedHeights)} heights remain without accepted body coverage.</p>
        {status.archiveCoverage.nftEraContiguous && <p className="cloud-scope">No unaccepted block heights in the reconciled NFT-era window.</p>}
        <p className="cloud-note">Latest verified collection cycle: {cloudDate(status.collectionCycleUtc)}</p>
        <p className="cloud-note">Public snapshot: {cloudDate(status.publishedUtc)}</p>
      </> : <p className="muted">{error ? 'Verified collection statistics are temporarily unavailable.' : 'Loading verified collection statistics…'}</p>}
      <p className="cloud-schedule">Collection monitoring runs every two minutes, with automated historical and live archive reconciliation every four hours.</p>
    </section>
    <section className="panel"><h2>What QNOID Trace investigates</h2><div className="parano1d-capabilities">
      <div><QnoidIcon name="nfts"/><h3>NFT collections</h3><p>Collection supply, holdings, recorded marketplace activity and original-recipient retention, where supported by the evidence.</p></div>
      <div><QnoidIcon name="trace"/><h3>Wallet relationships</h3><p>Recorded NOID payment connections and funding paths up to 10 wallet hops. Recognised exchanges are treated separately from participant wallets.</p></div>
      <div><QnoidIcon name="compute"/><h3>Historical context</h3><p>Verified archived observations and separately dated snapshots, preserving gaps and provenance.</p></div>
    </div><div className="notice">QNOID Trace is operational on dedicated cloud infrastructure. Further integration of the Trace software with the public dashboard is required before its full collection analysis and wallet investigation tools become available to users.</div></section>
    <section className="panel trace-analysis-panel">
      <div className="trace-analysis-heading"><h2>Input collection ID for analysis</h2><span className="product-status">Software integration pending</span></div>
      <p>Enter a Parano1d NFT collection ID. Once connected to QNOID Trace, the dashboard will show a Collection Overview by default, with optional Advanced Analysis. Information buttons will explain how each result is gathered in plain English.</p>
      <div className="trace-analysis-form"><label htmlFor="trace-collection-id">Collection ID</label><div className="trace-analysis-controls"><input id="trace-collection-id" type="text" autoComplete="off" spellCheck={false} placeholder="Enter collection ID" maxLength={128}/><button type="button" className="community-primary" disabled>Analyse collection</button></div><small>Public interactive analysis is not yet connected. No information is sent from this field.</small></div>
      <p className="notice">This research is provided for transparency and information only. Findings do not establish wrongdoing or misconduct by any individual, wallet holder or project.</p>
    </section>
  </>
}
