import { useRef, useState } from 'react'
import './CopyableFingerprint.css'

export default function CopyableFingerprint({
  value,
}: {
  value: string
}) {
  const codeRef = useRef<HTMLElement>(null)

  const [feedback, setFeedback] = useState({
    value: '',
    message: '',
  })

  const message = feedback.value === value
    ? feedback.message
    : ''

  async function copy() {
    try {
      await navigator.clipboard.writeText(value)
      setFeedback({ value, message: 'Copied!' })
    } catch {
      const selection = window.getSelection()
      const element = codeRef.current

      if (selection && element) {
        const range = document.createRange()
        range.selectNodeContents(element)
        selection.removeAllRanges()
        selection.addRange(range)

        setFeedback({
          value,
          message: 'Selected. Use your device copy command.',
        })
      } else {
        setFeedback({
          value,
          message: 'Select and copy the fingerprint manually.',
        })
      }
    }
  }

  return (
    <span className="qnoid-copyable-fingerprint">
      <code ref={codeRef}>{value}</code>

      <button
        type="button"
        className="qnoid-copy-button"
        aria-label="Copy fingerprint"
        onClick={copy}
      >
        {message === 'Copied!' ? 'Copied!' : 'Copy'}
      </button>

      {message && (
        <span
          className="qnoid-copy-feedback"
          role="status"
        >
          {message}
        </span>
      )}
    </span>
  )
}
