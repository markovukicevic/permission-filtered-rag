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

Technical Minimalist, adapted from the Mosaic Grid Architecture style prompt. Use an orderly, calm enterprise workspace: pale paper background, deep forest green as the primary action color, low-contrast hairline dividers, squared cards, open whitespace, and compact technical metadata. Use a restrained layout with a clear reading hierarchy. Avoid decorative mosaic backgrounds, oversized marketing typography, gradients, depth shadows, and ornamental illustration; this is a working search interface.

## Tokens

- Colors: paper `#F7F7F5`, white `#FFFFFF`, forest `#1A3C2B`, ink `#202522`, muted `#68716B`, line `rgba(58,58,56,0.20)`, soft green `#E7EEE9`, warning `#8C5B1A`, error `#9A3E32`.
- Typography: system sans-serif for interface and reading text; monospace for small labels, IDs, and technical metadata. Do not require remote font downloads.
- Type scale: 12px metadata, 14px secondary, 16px body, 20px section headings, 28–36px page title.
- Spacing: 4px base increments; 8, 12, 16, 24, 32, 48px common steps.
- Borders: 1px hairlines. Corner radius 0–4px. No drop shadows.
- Layout: content max width about 1200px, comfortable side margins; two-column query/result layout on wide screens and a single column on narrow screens.
- Motion: short 120–180ms ease-out transitions; honor reduced motion.

## Interaction and accessibility

Use semantic headings, labels, buttons, and form controls. Provide visible focus states, sufficient contrast, keyboard operation, and status updates via a live region. Keep the question editable after submission. Citations must be real buttons/links and communicate loading and unavailable states. The responsive layout must work on mobile without horizontal scrolling.

## API contract

- Base URL defaults to same-origin `/` for deployment and may be overridden locally during development.
- `POST /query` JSON: `{ "user_id": "a-manager", "question": "...", "limit": 3 }`.
- Query response: `{ "answer": "...", "citations": [{"document_id":"A-001"}], "demo_only": true }`.
- `GET /citations/{document_id}?user_id=<demo-user>` returns `{ "document_id": "...", "content": "...", "demo_only": true }`.
- `GET /healthz` returns `{ "status": "ok", "demo_only": true }`.
