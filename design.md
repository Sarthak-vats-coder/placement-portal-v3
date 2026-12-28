# Placement Portal design system

Hallmark v2.0.0 uses Console, graphite colourway, across the role selector and all role workspaces. The recruitment lifecycle and working records are the signature. The audience is portfolio visitors and campus recruitment users.

## Tokens and typography

`frontend/tokens.css` defines the graphite surfaces, pale ink, hairline rules and semantic colours. Amber identifies user actions and current selections; blue identifies measured records and counts. Green and red communicate outcomes. Host Grotesk serves headings, controls and text. Atkinson Hyperlegible Mono is reserved for measurements. Both fonts are self-hosted. The shared stylesheet is `frontend/portal.css`.

## Composition

The entry screen leads with a role-selection ledger and a connected four-stage workflow. The administrator workspace leads with an approval queue and measured pipeline. The student workspace combines an application ledger with interviews and progress. The recruiter workspace gives the total candidate count visual priority, alongside hiring stages and the shortlist. All use real API-derived records and clearly identify the sample workspace.

## Components

The responsive `PortalShell` and `Sidebar` provide compact navigation on desktop and an accessible disclosure on mobile. Tables, forms and details share hairline panels, restrained controls, concise headers and consistent data hierarchy. Rows that sit together share one surface and separators. Avoid ornamental shadows, invented figures and unrelated accents.

## States

Maintain visible focus, clear form labels, pending, error and empty feedback, and a reduced-motion fallback. Role selection rows are taller than ordinary controls to preserve their distinct descriptions and touch targets.
