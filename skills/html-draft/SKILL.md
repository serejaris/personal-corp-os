---
name: html-draft
description: Standalone HTML diagrams in flat engineering blueprint style using Tailwind v4 and D3 v7.
disable-model-invocation: true
---

# html-draft — Flat Engineering Blueprint Diagrams

Generate one HTML page that renders a technical diagram in a strict flat-blueprint aesthetic — the look of a printed engineering specification sheet, not a marketing landing.

**Stack:** Tailwind v4 via `@tailwindcss/browser` CDN for layout + utilities, D3 v7 via jsDelivr CDN for SVG-based diagrams (nodes, connectors, layouts, animations).

**Use this when** the user wants an architecture diagram, system flow, technical spec sheet, or component map as a standalone HTML artifact (suitable for slides, reports, exports).

**Don't use this for:**
- Inline schemas inside markdown documents — use a mermaid renderer instead
- Newspaper / reading-first single-column pages with monospace ink-on-cream feel
- Multi-section interactive explainers with pill navigation

## Design philosophy

Precise. Objective. High data-ink ratio (Tufte). Every pixel earns its place; nothing decorative. The stack is modern (Tailwind + D3) but the output looks like a printed engineering doc.

## Visual rules

### Flat, outlined, monochrome

- **No** drop shadows, gradients, glassmorphism, blur, rounded buttons
- 1px or 2px solid borders define structure
- White content blocks on a light-gray page background
- Accent: black, or a single semantic color (red for error, etc.) used sparingly
- Do **not** import a Tailwind component library — pure utility classes only

### Design tokens (declared once via `@theme`)

Declared once in the `@theme` block of the [Output template](#output-template) below. Tokens become Tailwind utilities automatically: `bg-c-canvas`, `border-c-border`, `border-c-border-strong`, `text-c-text-sub`, `font-ui`, `font-mono`.

### Typography

- Headings, labels: sans-serif (`font-ui`)
- Data, paths, code, IDs, version strings: `font-mono`

### Layout

- Whole diagram lives in a `.diagram-canvas` — bordered box with generous padding (`p-8` or more)
- Header: title + UPPERCASE subtitle, separated from body by a 1px bottom border
- Strict alignment via `grid` / `flex` utilities; no eyeballing

### Connectors

- Thin straight or orthogonal lines (1px solid)
- Dashed lines for abstract / logical relationships, never structural ones
- D3-rendered SVG for non-orthogonal arrows; Tailwind `border-t` / `border-l` for orthogonal CSS connectors

### Icons & badges

- Icons: simple stroke SVG (no fills, no detail) drawn via D3 or inline `<svg>`
- Badges: outlined or solid black/gray block, small uppercase mono text

## Hard requirements

1. **Tailwind v4 via browser CDN** — version-pinned `https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4`
2. **D3 v7 via jsDelivr CDN** — version-pinned `https://cdn.jsdelivr.net/npm/d3@7`
3. **Return only** the HTML — no markdown wrapper, no commentary outside the file
4. **Complete document** — `<!DOCTYPE html>` through `</html>`
5. **Design tokens** declared in a single `<style type="text/tailwindcss">` `@theme` block — no scattered custom CSS
6. **Custom CSS minimal** — only what Tailwind utilities cannot express (e.g. SVG marker definitions, complex pseudo-elements)
7. **No external fonts** (no Google Fonts, no Adobe Fonts) — only Tailwind + D3 CDNs

## Output template

```html
<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>[Diagram Title]</title>
    <script src="https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4"></script>
    <style type="text/tailwindcss">
      @theme {
        --color-c-bg: #f8fafc;          /* page background — slate-50 */
        --color-c-canvas: #ffffff;      /* diagram canvas */
        --color-c-border: #cbd5e1;      /* slate-300 */
        --color-c-border-strong: #94a3b8; /* slate-400 */
        --color-c-text-main: #0f172a;   /* slate-900 */
        --color-c-text-sub: #64748b;    /* slate-500 */
        --color-c-accent: #b91c1c;      /* red-700 — semantic only */
        --font-ui: system-ui, -apple-system, 'Segoe UI', sans-serif;
        --font-mono: 'SF Mono', Monaco, Consolas, monospace;
      }
    </style>
  </head>
  <body class="font-ui bg-c-bg text-c-text-main p-10">
    <div class="max-w-[1200px] mx-auto bg-c-canvas border-2 border-c-border-strong p-8">
      <header class="border-b border-c-border pb-4 mb-6 flex items-end justify-between">
        <div>
          <h1 class="text-2xl font-semibold">[Title]</h1>
          <p class="font-mono text-[11px] uppercase tracking-widest text-c-text-sub mt-1">
            [SUBTITLE]
          </p>
        </div>
        <div class="font-mono text-[11px] text-c-text-sub text-right">
          DOC-[ID]<br/>REV A
        </div>
      </header>

      <!-- Diagram content: Tailwind grid for spec sheets, D3 SVG for flows -->
      <section class="grid grid-cols-2 border border-c-border">
        <!-- spec cells, see snippets below -->
      </section>

      <!-- D3 mount point for SVG diagrams -->
      <svg id="d3-diagram" class="w-full border border-c-border mt-6" height="400"></svg>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/d3@7"></script>
    <script>
      // D3 diagram rendering — see references/d3-patterns.md
    </script>
  </body>
</html>
```

## Reusable component snippets

### Node / box

```html
<div class="bg-c-canvas border border-c-border p-3">
  <div class="text-[10px] uppercase tracking-wide text-c-text-sub">label</div>
  <div class="font-mono text-sm">value</div>
</div>
```

### Badge

```html
<span class="inline-block font-mono text-[10px] uppercase px-1.5 py-0.5 border border-c-text-main">
  ACTIVE
</span>

<span class="inline-block font-mono text-[10px] uppercase px-1.5 py-0.5 bg-c-text-main text-c-canvas">
  SCHEDULED
</span>

<span class="inline-block font-mono text-[10px] uppercase px-1.5 py-0.5 bg-c-accent text-c-canvas">
  OVERDUE
</span>
```

### Connector (orthogonal, CSS)

```html
<div class="border-t border-c-border"></div>
<div class="border-t border-dashed border-c-border"></div>
```

### Spec grid cell

```html
<div class="p-4 border-r border-b border-c-border last:border-r-0">
  <div class="text-[10px] uppercase tracking-wide text-c-text-sub mb-1">label</div>
  <div class="font-mono text-sm">value</div>
</div>
```

## D3 patterns

Use D3 when geometry is non-orthogonal, computed, or large enough that hand-placing nodes is unmaintainable. Read `references/d3-patterns.md` before writing D3 SVG code.

## Composition guide

- **Architecture diagram:** services as D3 rect nodes, data flow as solid SVG lines with arrow markers, dependencies as dashed
- **System flow:** linear stages left-to-right or top-to-bottom; decision points as outlined diamonds (D3 polygons); use Tailwind grid for non-flow sections of the same page
- **Spec sheet:** Tailwind grid of labeled cells, each with a mono value and a sans-serif label; status badge top-right of each cell
- **Component map:** nested boxes in HTML (Tailwind) for top level; D3 hierarchy for deep trees; badges on each node

## Quality bar

1. Mono and sans roles never bleed (don't put labels in mono or data in sans)
2. D3 code is readable — named variables, no one-letter chaining beyond what's idiomatic
3. The page renders correctly on first paint even before D3 mounts (no layout jump)

## When input is incomplete

- **No content** → ask for the diagram type (architecture / flow / spec sheet / component map) and the items to render
- **Vague subject** → propose a node list and ask for confirmation before rendering
- **User asks for a different library** (Mermaid inside, Recharts, Chart.js) → push back: this skill is Tailwind + D3 only; Mermaid is outside this skill (use a Mermaid renderer instead)
- **User asks for interactivity** (tooltips, drag, zoom) → confirm explicitly; default is static print-style

## Source

Methodology adapted from QoderWork's `drafter-diagram` skill (flat-engineering-blueprint visual system), restacked on Tailwind v4 + D3 v7.
