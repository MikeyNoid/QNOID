import { version as dashboardVersion } from '../package.json'
import useDashboardUpdates from './useDashboardUpdates'
import EvidenceVerifier from './verification/EvidenceVerifier'
import BackToTop from './BackToTop'
import EvidenceInfrastructure from './EvidenceInfrastructure'
import SoftwareLibrary from './SoftwareLibrary'
import EvidenceNFTGallery, { evidenceNFTCount } from './EvidenceNFTGallery'
import Parano1dBackground from './Parano1dBackground'
import { useEffect, useState } from 'react'
import './App.css'
import PermanodePage from './PermanodePage'
import QnoidIcon from './QnoidIcon'
import Experiment012Publication from './research/experiment012/Experiment012Publication'
import Experiment012Card from './research/experiment012/Experiment012Card'
import QuantumShieldComparativePublication from './research/quantumshield/baseline/QuantumShieldComparativePublication'
import QuantumShieldBaselineCard from './research/quantumshield/baseline/QuantumShieldBaselineCard'
import F11ResearchCard from './research/quantumshield/f11/F11ResearchCard'
import F11ResearchPublication from './research/quantumshield/f11/F11ResearchPublication'

import QSmartSelectComparativeCard from './research/qsmartselect/QSmartSelectComparativeCard'
import QSmartSelectComparativePublication from './research/qsmartselect/QSmartSelectComparativePublication'
import QSmartSelectLatestResearch from './research/qsmartselect/QSmartSelectLatestResearch'
import QSmartSelectLatestCard from './research/qsmartselect/QSmartSelectLatestCard'
import Parano1dHub, { Parano1dEntry, TraceOverview } from './parano1d/Parano1dHub'
import CommunityRequests from './parano1d/CommunityRequests'
import OwnershipCard from './research/parano1d/OwnershipCard'
import OwnershipPublication from './research/parano1d/OwnershipPublication'

const independenceStatement = 'QNOID is an independent research and development project and is not affiliated with the creators or developers of the Parano1d blockchain.'

// Single source for the research catalogue and publication counts.
type ResearchCategory = 'quantum' | 'parano1d' | 'combined'
const researchCategories: { id: 'all' | ResearchCategory; label: string }[] = [
  { id: 'all', label: 'All research' },
  { id: 'quantum', label: 'Quantum research' },
  { id: 'parano1d', label: 'Parano1d blockchain research' },
  { id: 'combined', label: 'Combined research' },
]
const scientificPublications: {
  product: string; destination: string; moduleHeading: string; libraryHeading: string;
  category: ResearchCategory;
  Card: React.ComponentType<{ heading: string; onOpen: () => void }>
}[] = [
  {
    product: 'smartselect',
    destination: 'qsmartselect-f11-comparative',
    category: 'quantum',
    moduleHeading: 'Comparative hardware research',
    libraryHeading: 'Integrated hardware optimisation research',
    Card: QSmartSelectComparativeCard,
  },
  {
    product: 'lab',
    destination: 'experiment-012',
    category: 'quantum',
    moduleHeading: 'Completed scientific experiments',
    libraryHeading: 'Available scientific publications',
    Card: Experiment012Card,
  },
  {
    product: 'shield',
    destination: 'quantumshield-baseline',
    category: 'combined',
    moduleHeading: 'QuantumShield scientific research',
    libraryHeading: 'Quantum security research',
    Card: QuantumShieldBaselineCard,
  },
  {
    product: 'shield',
    destination: 'quantumshield-f11',
    category: 'quantum',
    moduleHeading: 'Reversible elliptic curve research',
    libraryHeading: 'Reversible elliptic curve research',
    Card: F11ResearchCard,
  },
  {
    product: 'smartselect',
    destination: 'qsmartselect-v21',
    category: 'quantum',
    moduleHeading: 'Latest version and hardware research',
    libraryHeading: 'Latest QSmartSelect research checkpoint',
    Card: QSmartSelectLatestCard,
  },
  {
    product: 'parano1d',
    destination: 'ownership-proofs',
    category: 'parano1d',
    moduleHeading: 'Independent blockchain research',
    libraryHeading: 'Formal verification',
    Card: OwnershipCard,
  },
]

function PublicationCount({ count }: { count: number }) {
  return (
    <span className={`publication-count ${count > 0 ? 'has-publications' : ''}`}>
      {count} published research {count === 1 ? 'paper' : 'papers'}
    </span>
  )
}

const products = [
  {
    id: 'random',
    name: 'Random',
    symbol: '◇',
    colour: '#BBA5F5',
    status: 'Planned',
    description: 'Quantum-generated randomness.',
    detail: 'Research into quantum measurement, entropy and random number generation.'
  },
  {
    id: 'lab',
    name: 'Lab',
    symbol: '⚗',
    colour: '#73FEC4',
    status: 'Research established',
    description: 'Quantum experiments and scientific verification.',
    detail: 'Explore experimental methodology, hardware measurements and independently validated results.'
  },
  {
    id: 'optimise',
    name: 'Optimise',
    symbol: '◎',
    colour: '#34d399',
    status: 'Planned',
    description: 'Quantum-assisted optimisation.',
    detail: 'Future research into quantum and hybrid approaches to complex optimisation problems.'
  },
  {
    id: 'shield',
    name: 'Shield',
    symbol: '⬡',
    colour: '#91C9B9',
    status: 'In development',
    description: 'Quantum security and intelligence.',
    detail: 'QuantumShield cryptographic research and future experimental quantum machine learning.'
  },
  {
    id: 'compute',
    name: 'Compute',
    symbol: '▦',
    colour: '#fbbf24',
    status: 'Planned',
    description: 'Future quantum computing services.',
    detail: 'A proposed service environment for managing and executing quantum workloads.'
  },
  {
    id: 'smartselect',
    name: 'QSmartSelect',
    symbol: '⌘',
    colour: '#f472b6',
    status: 'In development',
    description: 'Calibration-aware optimisation of quantum workloads.',
    detail: 'The Heron-native independent optimiser: selects mathematically valid implementations and calibrated hardware for QuantumShield.'
  }
]

const permanentRoutes: Record<string,string> = {
  'experiment-012': '/research/experiment-012-r1-r5',
  'quantumshield-baseline': '/research/quantumshield/comparative',
  'quantumshield-f11': '/research/quantumshield/f11',
  'qsmartselect-f11-comparative': '/research/qsmartselect/f11-comparative',
  'qsmartselect-v21': '/research/qsmartselect/v2.1.0',
  'ownership-proofs': '/research/parano1d/ownership-proofs',
  permanode: '/permanode',
  parano1d: '/parano1d',
  trace: '/parano1d/trace',
  'research-requests': '/parano1d/requests',
  research: '/research',
}
const isStandalonePreview = window.location.protocol === 'file:'
const isReviewPreview = import.meta.env.VITE_QNOID_PREVIEW === '1' || isStandalonePreview
function locationPath() {
  return (isStandalonePreview ? window.location.hash.slice(1) : window.location.pathname).replace(/\/+$/, '') || '/'
}
function publicationRoute() {
  const path = locationPath()
  const match = Object.keys(permanentRoutes).find(page => permanentRoutes[page] === path)
  if (match) return match
  if (isStandalonePreview) {
    const destination = path.slice(1)
    if (products.some(p => p.id === destination) || ['overview','software','evidence-nfts','verification'].includes(destination)) return destination
  }
  return null
}
function isPublication(page: string) {
  return scientificPublications.some(publication => publication.destination === page)
}

function App() {
  const [page, setPage] = useState(
    () => publicationRoute() ?? window.history.state?.qnoidPage ?? 'overview'
  )
  const updates = useDashboardUpdates(isReviewPreview)
  const [menuOpen, setMenuOpen] = useState(false)
  const [researchFilter, setResearchFilter] = useState<'all' | ResearchCategory>('all')
  const [publicationOrigin, setPublicationOrigin] = useState(
    () => window.history.state?.qnoidOrigin ?? (publicationRoute() ? 'research' : 'lab')
  )

  useEffect(() => {
    function restorePage() {
      const state = window.history.state
      setPage(publicationRoute()
        ?? state?.qnoidPage ?? 'overview')
      setPublicationOrigin(state?.qnoidOrigin ?? 'research')
      setMenuOpen(false)
    }

    window.addEventListener('popstate', restorePage)
    return () => window.removeEventListener('popstate', restorePage)
  }, [])

  const selected = products.find(product => product.id === page)
  const selectedPublications = scientificPublications.filter(
    publication => publication.product === selected?.id
  )
  const visiblePublications = scientificPublications.filter(p => researchFilter === 'all' || p.category === researchFilter)

  function navigate(destination: string) {
    const nextPath = permanentRoutes[destination] ?? '/'
    const origin = isPublication(destination) ? page : publicationOrigin
    const currentPath = locationPath()
    const browserPath = isStandalonePreview
      ? '#' + (nextPath === '/' && destination !== 'overview' ? '/' + destination : nextPath)
      : nextPath
    if (destination !== page || nextPath !== currentPath) {
      window.history.replaceState(
        { ...window.history.state, qnoidPage: page, qnoidOrigin: publicationOrigin },
        '', window.location.href
      )
      window.history.pushState(
        { qnoidPage: destination, qnoidOrigin: origin, qnoidPrevious: page },
        '', browserPath
      )
    }
    if (isPublication(destination)) setPublicationOrigin(origin)
    setPage(destination)
    setMenuOpen(false)
    window.requestAnimationFrame(() => {
      window.scrollTo({ top: 0, left: 0, behavior: 'instant' })
    })
  }

  function returnFromPermanode() {
    if (window.history.state?.qnoidPrevious && window.history.state.qnoidPrevious !== 'permanode') {
      window.history.back()
    } else {
      navigate('parano1d')
    }
  }

  return (
    <div className="platform">
      <aside className={`sidebar ${menuOpen ? 'open' : ''}`}>
        <button className="brand" onClick={() => navigate('overview')}>
          <span className="brand-mark">
            <img
              className="qnoid-brand-logo"
              src={`${import.meta.env.BASE_URL}qnoid-logo.svg`}
              alt=""
              aria-hidden="true"
            />
          </span>
          <span>
            <strong>QNOID</strong>
            <small>QUANTUM TECHNOLOGY</small>
          </span>
        </button>

        <nav aria-label="Main navigation">
          <div className="nav-heading">WORKSPACE</div>
          <button
            className={`nav-item ${page === 'overview' ? 'active' : ''}`}
            onClick={() => navigate('overview')}
          >
            <span><QnoidIcon name="overview" /></span> Command Centre
          </button>

          <a
            className="nav-item"
            href="https://github.com/QNOID-Project"
            target="_blank"
            rel="noopener noreferrer"
            aria-label="GitHub Organisation (opens in a new tab)"
            style={{ textDecoration: 'none' }}
            onClick={() => setMenuOpen(false)}
          >
            <span><QnoidIcon name="software" /></span> GitHub Organisation ↗
          </a>

          <div className="nav-heading">QUANTUM PRODUCTS</div>

          {products.map(product => (
            <button
              key={product.id}
              className={`nav-item ${(page === product.id || (isPublication(page) && publicationOrigin === product.id)) ? 'active' : ''}`}
              onClick={() => navigate(product.id)}
            >
              <span style={{ color: product.colour }}>
                <QnoidIcon name={product.id} />
              </span>
              {product.name}
            </button>
          ))}

          <div className="nav-heading">PARANO1D ECOSYSTEM</div>

          <button
            className={`nav-item ${(page === 'parano1d' || (page === 'ownership-proofs' && publicationOrigin === 'parano1d')) ? 'active' : ''}`}
            onClick={() => navigate('parano1d')}
          >
            <span style={{color:'#73FEC4'}}><QnoidIcon name="parano1d" /></span> Parano1d Hub
          </button>
          <button
            className={`nav-item ${page === 'permanode' ? 'active' : ''}`}
            onClick={() => navigate('permanode')}
          >
            <span><QnoidIcon name="compute" /></span> Permanode
          </button>
          <button
            className={`nav-item ${page === 'trace' ? 'active' : ''}`}
            onClick={() => navigate('trace')}
          >
            <span><QnoidIcon name="trace" /></span> QNOID Trace
          </button>
          <button
            className={`nav-item ${(page === 'research-requests' || (page === 'ownership-proofs' && publicationOrigin === 'research-requests')) ? 'active' : ''}`}
            onClick={() => navigate('research-requests')}
          >
            <span><QnoidIcon name="requests" /></span> Research Requests
          </button>

          <div className="nav-heading">INFRASTRUCTURE</div>
          <button
            className={`nav-item ${(page === 'research' || (isPublication(page) && publicationOrigin === 'research')) ? 'active' : ''}`}
            onClick={() => navigate('research')}
          >
            <span><QnoidIcon name="research" /></span> Research Library
          </button>

          <button
            className={`nav-item ${page === 'software' ? 'active' : ''}`}
            onClick={() => navigate('software')}
          >
            <span><QnoidIcon name="software" /></span> Software Library
          </button>

          <button
            className={`nav-item ${(page === 'evidence-nfts' || ((page === 'experiment-012' || page === 'quantumshield-f11' || page === 'qsmartselect-f11-comparative') && publicationOrigin === 'evidence-nfts')) ? 'active' : ''}`}
            onClick={() => navigate('evidence-nfts')}
          >
            <span><QnoidIcon name="nfts" /></span> Evidence NFTs
            <span className="nav-item-count" aria-label={`${evidenceNFTCount} evidence NFTs`}>
              {evidenceNFTCount}
            </span>
          </button>

          <button
            className={`nav-item ${page === 'verification' ? 'active' : ''}`}
            onClick={() => navigate('verification')}
          >
            <span><QnoidIcon name="verification" /></span> Verification
          </button>
        </nav>

        <div className="sidebar-footer">
          <span className="status-dot" />
          {isReviewPreview ? 'Private layout preview' : 'Public dashboard'}
          <small>QNOID Dashboard v{dashboardVersion}</small>
        </div>
      </aside>

      <main className="main">
        <header className="topbar" id="dashboard-top" tabIndex={-1}>
          <button
            className="menu-toggle"
            aria-label="Toggle navigation"
            aria-expanded={menuOpen}
            onClick={() => setMenuOpen(!menuOpen)}
          >
            ☰
          </button>

          <span className="breadcrumb">
            QNOID / {selected?.name ?? (
              page === 'overview' ? 'Command Centre' :
              page === 'research' ? 'Research Library' :
              page === 'software' ? 'Software Library' :
              page === 'experiment-012' ? 'Experiment 012' :
              page === 'quantumshield-baseline' ? 'QuantumShield Comparative Assessment' :
              page === 'quantumshield-f11' ? 'QuantumShield F11' :
              page === 'qsmartselect-f11-comparative' ? 'QSmartSelect F11 Hardware Study' :
              page === 'qsmartselect-v21' ? 'QSmartSelect v2.1.0' :
              page === 'evidence-nfts' ? 'Evidence NFTs' :
              page === 'permanode' ? 'Permanode' :
              page === 'parano1d' ? 'Parano1d Research & Infrastructure' :
              page === 'trace' ? 'QNOID Trace' :
              page === 'research-requests' ? 'Community Research Requests' :
              page === 'ownership-proofs' ? 'Parano1d Ownership Proofs' : 'Verification'
            )}
          </span>

          <span className="environment">{isReviewPreview ? "PRIVATE REVIEW · NOT PUBLISHED" : "PUBLIC DASHBOARD"}</span>
        </header>

        <div className="content">
          {updates.updateAvailable && (
            <div className="notice" role="status">
              A dashboard update is available. Finish any unsaved work before refreshing.{' '}
              <button type="button" className="qnoid-copy-button" onClick={updates.reload}>Refresh dashboard</button>
            </div>
          )}
          {page === 'overview' && (
            <>
              <Parano1dBackground />
              <section className="hero">
                <div className="eyebrow">QUANTUM TECHNOLOGY PLATFORM</div>
                <h1>Quantum research.<br />
                  <span>Verifiable innovation.</span>
                </h1>
                <p className="home-catchphrase">
                  <span>Stay Parano1d</span>
                  <span>Verify Everything</span>
                </p>
                <p>
                  An integrated platform for quantum computing, independent Parano1d
                  blockchain research and verifiable scientific evidence.
                </p>
                <p className="qnoid-independence-home">{independenceStatement}</p>
                <div className="hero-tags">
                  <span>IBM Quantum</span>
                  <span>Parano1d</span>
                  <span>Scientific verification</span>
                </div>
              </section>

              <div className="section-heading">
                <div>
                  <div className="eyebrow">THE ECOSYSTEM</div>
                  <h2>Quantum computing products</h2>
                </div>
                <span className="muted">6 product environments</span>
              </div>

              <div className="product-grid">
                {products.map(product => (
                  <button
                    key={product.id}
                    className="product-card"
                    onClick={() => navigate(product.id)}
                  >
                    <span
                      className="product-symbol"
                      style={{ color: product.colour }}
                    >
                      <QnoidIcon name={product.id} />
                    </span>
                    <span className="product-status">
                      {product.status}
                    </span>
                    <h3>QNOID {product.name}</h3>
                    <p>{product.description}</p>
                    <span className="explore">Explore module →</span>
                  </button>
                ))}
              </div>

              <Parano1dEntry onNavigate={navigate} />

              <div className="section-heading">
                <div>
                  <div className="eyebrow">SCIENTIFIC KNOWLEDGE</div>
                  <h2>Research Library</h2>
                </div>
              </div>

              <button
                type="button"
                className="panel link-panel research-library-card"
                onClick={() => navigate('research')}
              >
                <span className="research-library-icon">
                  <QnoidIcon name="research" size={36} />
                </span>

                <span className="research-library-content">
                  <strong>Scientific Research Library</strong>
                  <span className="research-library-description">
                    Explore quantum experiments, Parano1d blockchain research,
                    comparative studies and reproducible evidence.
                  </span>
                  <span className="explore">
                    Explore research &rarr;
                  </span>
                </span>
              </button>
              <EvidenceInfrastructure
                onExplore={() => navigate('verification')}
              />
            </>
          )}

          {selected && (
            <>
              <section className="hero module-hero">
                <div className="eyebrow">QNOID PRODUCT ENVIRONMENT</div>
                <div className="large-symbol"
                  style={{ color: selected.colour }}>
                  <QnoidIcon name={selected.id} size={48} />
                </div>
                <h1>QNOID {selected.name}</h1>
                <p>{selected.description}</p>
                <div className="module-status-row">
                  <span className="product-status">{selected.status}</span>
                  <PublicationCount count={selectedPublications.length} />
                </div>
              </section>

              <section className="panel">
                <h2>Research and capabilities</h2>
                <p>{selected.detail}</p>
                <div className="notice">
                  {selected.id === 'smartselect' || selected.id === 'shield'
                    ? 'The integrated research workflow has been demonstrated on IBM quantum hardware. Direct live execution from the dashboard is not enabled.'
                    : 'This product environment is under construction. Live software integration has not yet been enabled.'}
                </div>
              </section>

              {selected.id === 'shield' && (
                <div className="infrastructure-grid">
                  <section className="panel">
                    <h3>Quantum Security</h3>
                    <p>Powered by the QuantumShield research engine.</p>
                  </section>
                  <section className="panel">
                    <h3>Quantum Intelligence</h3>
                    <p>Future experimental quantum machine learning.</p>
                  </section>
                </div>
              )}

              {selectedPublications.map(({ destination, moduleHeading, Card }) => (
                <Card
                  key={destination}
                  heading={moduleHeading}
                  onOpen={() => {
                    setPublicationOrigin(selected.id)
                    navigate(destination)
                  }}
                />
              ))}

              {selected.id === 'shield' && (
                <section className="panel">
                  <h2>QuantumShield × QSmartSelect — hardware execution</h2>
                  <p>QuantumShield defined the F11 modular doubling workload, QSmartSelect selected the calibrated implementation, and QuantumShield validated and executed the returned circuits on IBM Heron hardware.</p>
                  <p><strong>176,000 measurements:</strong> 35.45% joint success with QSmartSelect versus 16.08% with the automatic-layout control.</p>
                  <button type="button" className="qnoid-copy-button" onClick={() => { setPublicationOrigin('shield'); navigate('qsmartselect-f11-comparative') }}>View the complete comparative study &rarr;</button>
                </section>
              )}

              {selected.id === 'smartselect' && (
                <section className="panel">
                  <h3>Original SmartSelect research</h3>
                  <p className="muted">Existing SmartSelect research
                    remains independently preserved.</p>
                </section>
              )}
            </>
          )}

          {page === 'parano1d' && <Parano1dHub onNavigate={navigate} />}
          {page === 'trace' && <TraceOverview onNavigate={navigate} />}
          {page === 'research-requests' && <CommunityRequests onNavigate={navigate} />}
          {page === 'ownership-proofs' && (
            <>
              <div className="experiment-publication-navigation">
                <button type="button" onClick={() => navigate(publicationOrigin === 'parano1d' || publicationOrigin === 'research-requests' ? publicationOrigin : 'research')}>
                  &larr; Back to {publicationOrigin === 'parano1d' ? 'Parano1d' : publicationOrigin === 'research-requests' ? 'Research Requests' : 'Research Library'}
                </button>
              </div>
              <OwnershipPublication onVerify={() => navigate('verification')} />
            </>
          )}

          {page === 'research' && (
            <>
              <section className="hero">
                <div className="eyebrow">SCIENTIFIC KNOWLEDGE</div>
                <h1>Research Library</h1>
                <p>Rigorous science, accessible explanations and reproducible research across quantum technology and the Parano1d ecosystem.</p>
                <div className="module-status-row">
                  <PublicationCount count={scientificPublications.length} />
                </div>
              </section>
              <section className="panel research-filter-panel" aria-label="Research categories">
                <h2>Filter by research area</h2>
                <div className="research-filter-tabs">
                  {researchCategories.map(category=><button type="button" key={category.id} aria-pressed={researchFilter===category.id} onClick={()=>setResearchFilter(category.id)}>
                    {category.label}<span>{scientificPublications.filter(p=>category.id==='all'||p.category===category.id).length}</span>
                  </button>)}
                </div>
                <p className="research-list-summary" role="status">Showing {visiblePublications.length} research {visiblePublications.length===1?'entry':'entries'}</p>
              </section>
              {visiblePublications.map(({ destination, libraryHeading, Card, category }) => (
                <div key={destination} className="research-catalogue-item">
                  <span className={`research-category-tag ${category}`}>{researchCategories.find(c=>c.id===category)?.label}</span>
                  <Card heading={libraryHeading} onOpen={() => navigate(destination)} />
                </div>
              ))}

              <section className="panel">
                <h2>Dual-Layer Scientific Communication</h2>
                <p>Each scientific publication pairs its technical methodology and findings with plain-English explanations, evidence and limitations.</p>
              </section>
            </>
          )}

          {page === 'experiment-012' && (
            <>
              <div className="experiment-publication-navigation">
                <button
                  type="button"
                  onClick={() => navigate(publicationOrigin)}
                >
                  &larr; Back to {publicationOrigin === 'lab'
                    ? 'QNOID Lab'
                    : publicationOrigin === 'evidence-nfts'
                      ? 'Evidence NFTs'
                      : 'Research Library'}
                </button>
              </div>

              <Experiment012Publication />
            </>
          )}

          {page === 'quantumshield-baseline' && (
            <>
              <div className="experiment-publication-navigation">
                <button
                  type="button"
                  onClick={() => navigate(publicationOrigin)}
                >
                  &larr; Back to {publicationOrigin === 'shield'
                    ? 'QNOID Shield'
                    : 'Research Library'}
                </button>
              </div>

              <QuantumShieldComparativePublication />
            </>
          )}

          {page === 'quantumshield-f11' && (
            <>
              <div className="experiment-publication-navigation">
                <button
                  type="button"
                  onClick={() => navigate(publicationOrigin)}
                >
                  &larr; Back to {publicationOrigin === 'shield'
                    ? 'QNOID Shield'
                    : publicationOrigin === 'evidence-nfts'
                      ? 'Evidence NFTs'
                      : 'Research Library'}
                </button>
              </div>

              <F11ResearchPublication />
            </>
          )}

          {page === 'qsmartselect-f11-comparative' && (
            <>
              <div className="experiment-publication-navigation">
                <button type="button" onClick={() => navigate(publicationOrigin)}>
                  &larr; Back to {publicationOrigin === 'smartselect' ? 'QSmartSelect' : publicationOrigin === 'shield' ? 'QNOID Shield' : publicationOrigin === 'evidence-nfts' ? 'Evidence NFTs' : 'Research Library'}
                </button>
              </div>
              <QSmartSelectComparativePublication onVerify={() => navigate('verification')} />
            </>
          )}

          {page === 'qsmartselect-v21' && (
            <>
              <div className="experiment-publication-navigation">
                <button type="button" onClick={() => navigate(publicationOrigin)}>
                  &larr; Back to {publicationOrigin === 'smartselect' ? 'QSmartSelect' : 'Research Library'}
                </button>
              </div>
              <QSmartSelectLatestResearch />
            </>
          )}

          {page === 'permanode' && <PermanodePage />}

          {page === 'software' && (
            <SoftwareLibrary />
          )}

          {page === 'evidence-nfts' && (
            <EvidenceNFTGallery
              onOpenResearch={destination => {
                setPublicationOrigin('evidence-nfts')
                navigate(destination)
              }}
            />
          )}

          {page === 'verification' && (
            <>
              <section className="hero">
                <div className="eyebrow">EVIDENCE INTEGRITY</div>
                <h1>Verification</h1>
                <p>Transparent research and tamper-evident records.</p>
              </section>
              <EvidenceVerifier />
              <div className="infrastructure-grid">
                <section className="panel">
                  <h3>Scientific verification</h3>
                  <p>Independent analysis of experimental data.</p>
                </section>
                <section className="panel">
                  <h3>SHA-256 fingerprints</h3>
                  <p>Cryptographic integrity checks for evidence files.</p>
                </section>
                <section className="panel">
                  <h3>Parano1d integration</h3>
                  <p>Blockchain anchoring of research evidence.</p>
                </section>
                <section className="panel">
                  <h3>Evidence provenance</h3>
                  <p>Traceable experimental records and methodology.</p>
                </section>
              </div>

            </>
          )}

          <footer className="footer">
            <span>QNOID · Quantum Technology Platform</span>
            <span>{isReviewPreview ? 'Development preview' : 'Public research dashboard'} · v{dashboardVersion}</span>
            <span className="qnoid-independence-footer">{independenceStatement}</span>
          </footer>
        </div>
        <BackToTop hidden={menuOpen} onReturn={page === 'permanode' ? returnFromPermanode : undefined} />
      </main>
    </div>
  )
}

export default App