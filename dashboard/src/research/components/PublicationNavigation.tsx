import { useEffect, useState } from 'react'
import './PublicationRefinements.css'

export interface PublicationSection {
  id: string
  title: string
}

export default function PublicationNavigation({
  sections,
}: {
  sections: PublicationSection[]
}) {
  const [showTop, setShowTop] = useState(false)

  useEffect(() => {
    const update = () => setShowTop(window.scrollY > 600)
    update()
    window.addEventListener('scroll', update, { passive: true })

    return () => window.removeEventListener('scroll', update)
  }, [])

  function goTo(id: string) {
    const target = document.getElementById(id)

    if (!target) return

    const reduced = window.matchMedia(
      '(prefers-reduced-motion: reduce)'
    ).matches

    target.focus({ preventScroll: true })

    target.scrollIntoView({
      behavior: reduced ? 'instant' : 'smooth',
      block: 'start',
    })
  }

  return (
    <>
      <nav
        className="publication-contents"
        aria-label="Scientific publication contents"
      >
        <div className="publication-contents-label">
          RESEARCH NAVIGATION
        </div>

        <h2>Publication contents</h2>

        <p>Jump directly to any section of this publication.</p>

        <div className="publication-contents-grid">
          {sections.map(section => (
            <button
              type="button"
              key={section.id}
              onClick={() => goTo(section.id)}
            >
              <span>{section.title}</span>
              <span aria-hidden="true">&rarr;</span>
            </button>
          ))}
        </div>
      </nav>

      {showTop && (
        <button
          type="button"
          className="publication-back-top"
          onClick={() => goTo('publication-top')}
          aria-label="Return to publication top"
        >
          <span aria-hidden="true">&uarr;</span>
          Back to top
        </button>
      )}
    </>
  )
}