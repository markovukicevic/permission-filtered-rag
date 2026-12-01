# Permission-Filtered Contract Search — Design System

## Product and audience

A web demo for procurement teams to ask natural-language questions about supplier contracts and inspect cited source documents. Its central product promise is that answers and citation access follow tenant and role permissions. Users can switch among synthetic demo identities to demonstrate the permission boundary. Make clear in the UI that identity selection and fixture data are for demo purposes only.

## Information architecture

- One responsive application page with a compact header, identity selector, query workspace, answer area, citations, and a small system/data status panel.
- The primary action is asking a question. Include a useful starter query: “What is the payment term for orders over 10000?”
- Display the selected synthetic user and role clearly. Provide choices for `a-manager`, `a-clerk`, `b-clerk`, and `a-no-access`, with human-readable company/role labels.
- Answer and cited document IDs come from `POST /query`. Opening a citation calls `GET /citations/{document_id}?user_id=...`; show the returned source text in a readable side panel or dialog.
- Support busy, empty, API error, no citation, and permission-denied states. Do not imply the user selector is authentication or that the sample app is production-ready.

## Visual direction

Use the MarkoVu portfolio palette, adapted for a calm, readable enterprise workspace. The light MarkoVu palette uses neutral gray surfaces and blue/violet accents. Use a soft gray page background, white content surfaces, near-black text, thin gray borders, and deep violet for the main action. Use blue sparingly for secondary emphasis. Keep the existing practical dashboard layout, whitespace, and compact technical metadata. Do not retain forest green as a brand color. Avoid decorative mosaic backgrounds, oversized marketing typography, gradients on cards, depth shadows, and ornamental illustration; this is a working search interface.

## Tokens

- MarkoVu core palette: blue `#2776FC`, light blue `#DBE8FF`, violet `#532EFC`, light violet `#E3DCFF`, mint `#11FBDB`, amber `#FFAA11`, gray scale `#FAFAFA`, `#F4F4F5`, `#E4E4E7`, `#D4D4D8`, `#A1A1AA`, `#71717A`, `#52525B`, `#3F3F46`, `#27272A`, `#18181B`, `#09090B`.
- Light UI semantic colors: page `#F4F4F5`, surface `#FFFFFF`, ink `#18181B`, muted `#52525B`, line `#E4E4E7`, primary action `#532EFC` with white text, blue accent `#2776FC` for small accents, soft selection `#E3DCFF`, success accent `#11FBDB` with dark readable text, warning accent `#FFAA11` with dark readable text, error `#9D2C22`.
- Do not use pale blue or pale violet as text or filled small-text button backgrounds with white labels. Maintain accessible text contrast; use violet `#532EFC` rather than blue `#2776FC` for white-on-color primary buttons.
- Typography: system sans-serif for interface and reading text; monospace for small labels, IDs, and technical metadata. Do not require remote font downloads.
- Type scale: 12px metadata, 14px secondary, 16px body, 20px section headings, 28–36px page title.
- Spacing: 4px base increments; 8, 12, 16, 24, 32, 48px common steps.
- Borders: 1px hairlines. Corner radius 0–4px. No drop shadows.
- Layout: content max width about 1200px, comfortable side margins; two-column query/result layout on wide screens and a single column on narrow screens.
- Motion: short 120–180ms ease-out transitions; honor reduced motion.

## Theme scope

Keep this iteration in the existing light theme. The palette also has MarkoVu dark-theme values, but do not add a theme switcher or redesign theme behavior in this pass.

## Interaction and accessibility

Use semantic headings, labels, buttons, and form controls. Provide visible focus states, sufficient contrast, keyboard operation, and status updates via a live region. Keep the question editable after submission. Citations must be real buttons/links and communicate loading and unavailable states. The responsive layout must work on mobile without horizontal scrolling.

## API contract

- Base URL defaults to same-origin `/` for deployment and may be overridden locally during development.
- `POST /query` JSON: `{ "user_id": "a-manager", "question": "...", "limit": 3 }`.
- Query response: `{ "answer": "...", "citations": [{"document_id":"A-001"}], "demo_only": true }`.
- `GET /citations/{document_id}?user_id=<demo-user>` returns `{ "document_id": "...", "content": "...", "demo_only": true }`.
- `GET /healthz` returns `{ "status": "ok", "demo_only": true }`.
- For the example question as `a-manager`, the real extractive fixture answer states that orders over €10,000 are payable within 45 days; cite `A-002`. Never show the older unsupported 60-day sample.
