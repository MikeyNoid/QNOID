import { useEffect, useState } from 'react'
import './research/components/PublicationRefinements.css'

export default function BackToTop({
  hidden = false,
  onReturn,
}: {
  hidden?: boolean
  onReturn?: () => void
}) {
  const [visible, setVisible] = useState(false)

  useEffect(() => {
    const update = () => setVisible(window.scrollY > 300)

    update()

    window.addEventListener('scroll', update, { passive: true })
    window.addEventListener('resize', update)

    return () => {
      window.removeEventListener('scroll', update)
      window.removeEventListener('resize', update)
    }
  }, [])

  function returnToTop() {
    const reduced = window.matchMedia(
      '(prefers-reduced-motion: reduce)'
    ).matches

    document.getElementById('dashboard-top')?.focus({
      preventScroll: true,
    })

    window.scrollTo({
      top: 0,
      left: 0,
      behavior: reduced ? 'instant' : 'smooth',
    })
  }

  if ((!visible && !onReturn) || hidden) {
    return null
  }

  return (
    <button
      type="button"
      className="publication-back-top"
      onClick={onReturn ?? returnToTop}
      aria-label={onReturn ? 'Return' : 'Return to dashboard page top'}
    >
      <span aria-hidden="true">{onReturn ? '←' : '↑'}</span>
      {onReturn ? 'Return' : 'Back to top'}
    </button>
  )
}
