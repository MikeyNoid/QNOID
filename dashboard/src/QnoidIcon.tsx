type IconProps = {
  name: string
  size?: number
  className?: string
}

export default function QnoidIcon({
  name,
  size = 24,
  className
}: IconProps) {
  const shapes = {
    random: (
      <>
        <rect x="3" y="3" width="18" height="18" rx="4" />
        <circle cx="7" cy="7" r="1" />
        <circle cx="17" cy="7" r="1" />
        <circle cx="12" cy="12" r="1" />
        <circle cx="7" cy="17" r="1" />
        <circle cx="17" cy="17" r="1" />
      </>
    ),
    lab: (
      <>
        <path d="M9 3h6M10 3v7l-6 9a1.5 1.5 0 0 0 1.3 2h13.4a1.5 1.5 0 0 0 1.3-2l-6-9V3" />
        <path d="M7 16h10" />
        <circle cx="11" cy="18" r=".5" />
      </>
    ),
    optimise: (
      <>
        <rect x="9" y="2" width="6" height="6" rx="1" />
        <rect x="2" y="16" width="6" height="6" rx="1" />
        <rect x="16" y="16" width="6" height="6" rx="1" />
        <path d="M12 8v4M5 16v-4h14v4" />
      </>
    ),
    shield: (
      <>
        <path d="M12 2 21 6v6c0 5-5 8-9 10-4-2-9-5-9-10V6z" />
        <path d="m8 12 3 3 5-6" />
      </>
    ),
    compute: (
      <>
        <rect x="3" y="3" width="18" height="7" rx="2" />
        <rect x="3" y="14" width="18" height="7" rx="2" />
        <path d="M7 6.5h.01M7 17.5h.01M11 6.5h6M11 17.5h6" />
      </>
    ),
    smartselect: (
      <>
        <rect x="6" y="6" width="12" height="12" rx="2" />
        <rect x="9" y="9" width="6" height="6" rx="1" />
        <path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4" />
      </>
    ),
    overview: (
      <>
        <rect x="3" y="3" width="7" height="7" rx="1" />
        <rect x="14" y="3" width="7" height="7" rx="1" />
        <rect x="3" y="14" width="7" height="7" rx="1" />
        <rect x="14" y="14" width="7" height="7" rx="1" />
      </>
    ),
    research: (
      <>
        <path d="M12 5C8 2 4 3 2 4v15c4-2 7-1 10 1 3-2 6-3 10-1V4c-2-1-6-2-10 1z" />
        <path d="M12 5v15" />
      </>
    ),
    software: (
      <>
        <path d="m8 6-6 6 6 6M16 6l6 6-6 6M14 3l-4 18" />
      </>
    ),
    nfts: (
      <>
        <rect x="3" y="3" width="14" height="14" rx="2" />
        <path d="M7 17v2a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-2" />
        <circle cx="8" cy="8" r="1.5" />
        <path d="m4 14 4-4 3 3 3-3 3 3" />
      </>
    ),
    parano1d: (
      <>
        <path d="M9 15l6-6M8 16l-1 1a4 4 0 0 1-6-6l5-5a4 4 0 0 1 6 0M16 8l1-1a4 4 0 0 1 6 6l-5 5a4 4 0 0 1-6 0" transform="translate(0 0) scale(.94) translate(.7 .7)"/>
      </>
    ),
    trace: (
      <>
        <circle cx="10" cy="10" r="6"/>
        <path d="m15 15 6 6M7 10h6M10 7v6"/>
      </>
    ),
    requests: (
      <>
        <path d="M21 4H3v13h5l4 4 4-4h5z"/>
        <path d="M7 8h10M7 12h7"/>
      </>
    ),
    verification: (
      <>
        <path d="M12 2 21 7v10l-9 5-9-5V7z" />
        <path d="m8 12 3 3 5-6" />
      </>
    )
  }

  const shape = shapes[name as keyof typeof shapes]

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.7"
      strokeLinecap="round"
      strokeLinejoin="round"
      className={className}
      aria-hidden="true"
      focusable="false"
    >
      {shape ?? shapes.overview}
    </svg>
  )
}