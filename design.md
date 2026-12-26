# Placement Portal design system

Hallmark v2.0.0, Coral, modern-minimal app screen. The interface is a campus recruitment workspace designed for portfolio visitors and regular account holders. Its signature is the recruitment lifecycle, represented by the role selector and real application counts in hiring pipelines.

## Tokens

The single source is `frontend/tokens.css`; `frontend/portal.css` applies the tokens to Bootstrap and the workspace components. Use warm paper, cotton record surfaces, ink text, thin neutral rules and coral for focus and meaningful actions. Keep colour, spacing and font values in the token layer. Use tabular numerals for metrics. Use the semantic status tokens for application and approval outcomes.

## Layout

Use the responsive `PortalShell` and shared `DataTable`, `DetailsCard`, and `BaseForm`. Desktop navigation is a side rail with a compact top bar. Small screens use a scrollable horizontal navigation row. Every dashboard begins with its page heading and real API-derived figures, then task-oriented queues or timelines. Keep figures, tables and controls visually calm, with no heavy shadows or invented claims. Demo records are explicitly sample data.

## States

Forms need visible labels, focus, pending and error feedback. Dashboard and list routes show loading, empty and error states and a retry option where relevant. Buttons are subdued ink or neutral stock with a consistent radius. Respect reduced-motion and keyboard navigation. The three role selection cards intentionally have a taller touch target to display role descriptions.
