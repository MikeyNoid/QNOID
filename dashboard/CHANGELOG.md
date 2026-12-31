# QNOID Dashboard — version history

This history tracks the public dashboard software, not the separately versioned
research, scientific evidence packages, NFT commitments or installed tools.

## v1.0.6 — 2026-12-31

- NOID Trace describes the approved Collection Overview and optional Advanced
  Analysis views, plain-English explanations, recorded retention and wallet
  tracing. Public analysis remains disabled; no collection results are published.

## v1.0.5 — 2026-12-31

- Mobile Permanode timeline information bubbles now use the viewport width,
  with larger text and comfortable spacing above the Return button.
  Desktop tooltips, milestone positions and published blockchain data are
  unchanged.

## v1.0.4 — 2026-12-31

- Community Research Requests visibly marked as not live yet on desktop
  and mobile. The form can be previewed locally; the dashboard's GitHub
  submission link is disabled until the service launches.

## v1.0.3 — 2026-12-31

- Hide the numerical live-recorder total in the mobile Permanode legend,
  retaining the purple colour key and the desktop display. Archive totals,
  published recorder data and the raised v2.0 label remain unchanged.

## v1.0.2 — 2026-12-31

- Raised the v2.0 activation label on the mobile Permanode timeline and
  extended its connector so it no longer overlaps NFT activation.
  All milestone heights, recorder statistics and desktop layout are unchanged.

## v1.0.1 — 2026-12-31

- Dashboard-wide detection of newly published builds, including on mobile
  when returning to an open browser tab. Refreshes preserve the current
  dashboard view and defer while input is unsaved.
- Permanode snapshots refresh on opening, foreground return, reconnection
  and once per minute while visible. Requests bypass cached responses; an
  older or invalid snapshot cannot replace a newer accepted snapshot.
- Every build emits a content-derived release identity and verifies matching
  HTML on all permanent routes. Recorder-only updates do not force full
  dashboard reloads. Cached pages whose previous application bundle has
  been retired recover using the newest available release.
- No changes to scientific evidence or recorded blockchain data.

## v1.0.0 — 2026-12-31

First stable public dashboard milestone, consolidating the work already delivered:

- Six quantum technology product environments and a reusable publication layout
  with technical findings and plain English explanations.
- Research Library covering quantum, Parano1d and combined research.
- QNOID Verify, SHA-256 evidence verification, evidence downloads and four
  scientific evidence NFTs.
- Software Library and research provenance infrastructure.
- Parano1d Research & Infrastructure hub, Permanode blockchain history and
  automatically refreshed public archive statistics.
- QNOID Trace overview and collection-ID analysis interface (live connection in
  development).
- Community Research Requests scoped to the Parano1d ecosystem.
- Independent verification report on Parano1d's first machine-checked ownership
  proofs and its registered evidence package.
- Public independence statement, responsive NFT card alignment and the mobile
  QNOID Trace shortcut.

The dashboard release number is displayed from the package version. All existing
research versions, published evidence files, fingerprints, NFT artwork and
blockchain commitments are preserved.

## v0.1.0 — previous public development baseline

The previous dashboard label used during initial development and progressive
publication. Earlier changes remain available in the Git commit history; no
historical release numbers or dates have been retrospectively assigned.

## Versioning policy

- **Patch (1.0.x):** corrections, minor layout improvements and bug fixes.
- **Minor (1.x.0):** new dashboard capabilities or substantial integrations.
- **Major (x.0.0):** major platform releases or breaking changes.

Routine Permanode data refreshes do not change the dashboard software version.
Research publications, evidence packages and individual software products keep
their own versioning and fingerprints. Update this history and the dashboard
package version together for intentional software releases.
