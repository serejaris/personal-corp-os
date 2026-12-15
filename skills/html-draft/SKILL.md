---
name: html-draft
description: Standalone HTML diagrams in flat engineering blueprint style using Tailwind v4 and D3 v7.
disable-model-invocation: true
---

# html-draft

Generate a standalone HTML page rendering a technical diagram (architecture diagram, system flow, spec sheet, or component map) in flat engineering blueprint style for slides, reports, or exports.

Out of scope: inline markdown diagrams (use Mermaid), single-column editorial reading pages, and multi-section interactive explainers with pill navigation.

## Visual Rules

- **Flat, outlined, monochrome:** white content blocks on light-gray background, 1px or 2px solid borders, black accent plus at most one semantic accent color (for example red for errors). No drop shadows, gradients, blur, glassmorphism, rounded buttons, or Tailwind component libraries.
- **Design tokens:** declare tokens once in the template's `<style type="text/tailwindcss">` `@theme` block (`bg-c-canvas`, `border-c-border`, `border-c-border-strong`, `text-c-text-sub`, `font-ui`, `font-mono`). Avoid scattered custom CSS except rules Tailwind cannot express (such as SVG markers).
- **Typography:** sans-serif (`font-ui`) for headings and labels, monospace (`font-mono`) for data, paths, code, IDs, and versions. Keep the two roles strictly separated.
- **Layout:** wrap the diagram in a bordered canvas container with `p-8` or wider padding, a header (title plus uppercase subtitle over a 1px bottom border), and strict `grid` or `flex` alignment.
- **Connectors:** 1px solid straight or orthogonal lines for structural links, dashed lines for logical dependencies. Use Tailwind `border-t`/`border-l` for orthogonal CSS connectors and D3 SVG for non-orthogonal arrows.
- **Icons and badges:** stroke-only SVG icons without fills, outlined or solid black/gray badges in small uppercase mono text.

## Hard Requirements

1. Pin Tailwind v4 via `https://cdn.jsdelivr.net/npm/@tailwindcss/browser@4` and D3 v7 via `https://cdn.jsdelivr.net/npm/d3@7`. Load no external fonts.
2. Declare tokens once in `@theme` and keep first paint layout stable before D3 mounts.
3. **Final render step only:** once incomplete-input questions below are resolved, return only the complete raw HTML document (`<!DOCTYPE html>` through `</html>`) with no markdown fence or surrounding prose.

## When Input Is Incomplete

Resolve these before entering the final HTML render step:

- **No content:** ask for diagram type (architecture, flow, spec sheet, or component map) and items to render.
- **Vague subject:** propose a node list and wait for confirmation.
- **Other library requested** (Mermaid, Recharts, Chart.js): decline and explain this skill outputs Tailwind v4 plus D3 v7 only (recommend a Mermaid renderer for Mermaid).
- **Interactivity requested** (tooltips, drag, zoom): confirm explicitly because static print style is default.

## Output Template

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
        --color-c-bg: #f8fafc;          /* page background, slate-50 */
        --color-c-canvas: #ffffff;      /* diagram canvas */
        --color-c-border: #cbd5e1;      /* slate-300 */
        --color-c-border-strong: #94a3b8; /* slate-400 */
        --color-c-text-main: #0f172a;   /* slate-900 */
        --color-c-text-sub: #64748b;    /* slate-500 */
        --color-c-accent: #b91c1c;      /* red-700, semantic only */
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
      // D3 diagram rendering: see references/d3-patterns.md
    </script>
  </body>
</html>
```

## Component Snippets

Node box:

```html
<div class="bg-c-canvas border border-c-border p-3">
  <div class="text-[10px] uppercase tracking-wide text-c-text-sub">label</div>
  <div class="font-mono text-sm">value</div>
</div>
```

Badges:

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

Orthogonal CSS connectors:

```html
<div class="border-t border-c-border"></div>
<div class="border-t border-dashed border-c-border"></div>
```

Spec grid cell:

```html
<div class="p-4 border-r border-b border-c-border last:border-r-0">
  <div class="text-[10px] uppercase tracking-wide text-c-text-sub mb-1">label</div>
  <div class="font-mono text-sm">value</div>
</div>
```

## Composition and D3

Read [`references/d3-patterns.md`](references/d3-patterns.md) before writing D3 SVG code. Use named variables in D3 scripts.

- **Architecture diagram:** services as D3 rect nodes, solid SVG arrow links for data flow, dashed links for dependencies.
- **System flow:** left-to-right or top-to-bottom stages, outlined D3 polygon diamonds for decisions, Tailwind grids for supporting sections.
- **Spec sheet:** Tailwind grid of labeled cells with sans label, mono value, and top-right status badge.
- **Component map:** nested Tailwind boxes for top levels, D3 hierarchy for deep trees, badges on nodes.

Methodology adapted from QoderWork's `drafter-diagram` visual system, rebuilt on Tailwind v4 and D3 v7.
