# Orc Brand Design System Reference

Pure brand specification for orc plugin dark theme. No workflow or orchestration — use `/orc:vibe-code` for implementation guidance.

> Design direction documented in `docs/adr/ADR5.001-landing-page-design-direction.md`

---

## Color Palette

Three-layer token architecture: primitives → semantic → component.

### Primary Colors (Primitives)

| Token | Value | Usage |
|-------|-------|-------|
| `--gray-950` | `#0D0D0D` | Page background |
| `--gray-900` | `#161618` | Surface / sections |
| `--gray-850` | `#1E1E20` | Cards, elevated panels |
| `--gray-800` | `#2A2A2C` | Borders, dividers |
| `--gray-700` | `#3A3A3C` | Hover states, subtle borders |
| `--gray-500` | `#636366` | Disabled text |
| `--gray-400` | `#8A8A8A` | Muted / secondary text |
| `--gray-200` | `#C7C7C7` | Tertiary text |
| `--gray-100` | `#E8E6E3` | Primary text |
| `--white` | `#FAFAFA` | Bright headings, emphasis |

### Secondary / Neutral Colors (Semantic)

| Token | Value | Usage |
|-------|-------|-------|
| `--color-bg-base` | `var(--gray-950)` | Page background |
| `--color-bg-surface` | `var(--gray-900)` | Section backgrounds |
| `--color-bg-elevated` | `var(--gray-850)` | Cards, panels |
| `--color-border` | `var(--gray-800)` | Default borders |
| `--color-border-subtle` | `var(--gray-700)` | Hover borders |
| `--color-text-primary` | `var(--gray-100)` | Body text |
| `--color-text-muted` | `var(--gray-400)` | Secondary text (4.8:1 contrast on base) |
| `--color-text-heading` | `var(--white)` | Headings, emphasis |

### Accent Colors

| Color | Value | Usage |
|-------|-------|-------|
| Amber (primary accent) | `#E8A04A` | CTAs, links, interactive highlights |
| Amber light | `#F0C078` | Hover states on accent |
| Amber dim | `rgba(232, 160, 74, 0.15)` | Accent backgrounds, badges |
| Green | `#4ADE80` | Success states, terminal prompt |
| Red | `#F87171` | Error states |

---

## Typography

### Font Families

| Role | Font | Source | Usage |
|------|------|--------|-------|
| Display | Inter | Google Fonts (variable) | Titles, headings, navigation |
| Body | Inter | Google Fonts (variable) | All body text, descriptions |
| Mono | JetBrains Mono | Google Fonts (OFL-1.1) | Code blocks, terminal snippets, install commands |

### Type Scale

| Class | Size | Weight | Letter-spacing | Line-height |
|-------|------|--------|----------------|-------------|
| `text-hero` | 64px | 800 | -0.03em | 1.1 |
| `text-heading-lg` | 36px | 700 | -0.02em | 1.2 |
| `text-heading-md` | 24px | 600 | -0.01em | 1.3 |
| `text-heading-sm` | 18px | 600 | 0 | 1.4 |
| `text-body` | 16px | 400 | 0 | 1.6 |
| `text-body-sm` | 14px | 400 | 0 | 1.5 |
| `text-mono-lg` | 18px | 400 | 0 | 1.5 |
| `text-mono` | 14px | 400 | 0 | 1.6 |
| `text-mono-sm` | 12px | 400 | 0.02em | 1.5 |

---

## Border System

### Border Utilities

```css
.border-default {
  border: 1px solid var(--color-border);
}
.border-subtle {
  border: 1px solid var(--color-border-subtle);
}
.border-accent {
  border: 1px solid var(--amber);
}
```

### Corner Radii

| Token | Value | Usage |
|-------|-------|-------|
| `--radius-sm` | 4px | Buttons, badges |
| `--radius-md` | 8px | Cards, code blocks |
| `--radius-lg` | 12px | Panels, modals |
| `--radius-full` | 9999px | Pills, tags |

---

## Layout Shell

Single-page landing layout. No sidebar, no complex navigation.

### Page Structure

```html
<body class="bg-base text-primary">
  <!-- Sticky nav -->
  <nav class="nav">...</nav>

  <!-- Hero section: full viewport -->
  <section class="hero">...</section>

  <!-- Feature grid -->
  <section class="features">...</section>

  <!-- Code examples -->
  <section class="examples">...</section>

  <!-- Install / CTA -->
  <section class="install">...</section>

  <!-- Footer -->
  <footer class="footer">...</footer>
</body>
```

**Layout rules:**
- Max content width: `960px`, centered with auto margins
- Section padding: `80px 24px` (vertical, horizontal)
- Mobile section padding: `48px 16px`
- Hero is `min-height: 100vh` with flexbox centering

---

## Card Patterns

### Feature Card

```html
<div class="card">
  <div class="card-icon"><!-- SVG or emoji --></div>
  <h3 class="card-title">Feature Name</h3>
  <p class="card-desc">One-line description of the feature.</p>
</div>
```

```css
.card {
  background: var(--color-bg-elevated);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: 24px;
  transition: border-color 0.2s;
}
.card:hover {
  border-color: var(--color-border-subtle);
}
```

### Terminal Block

```html
<div class="terminal">
  <div class="terminal-chrome">
    <span class="dot red"></span>
    <span class="dot yellow"></span>
    <span class="dot green"></span>
    <span class="terminal-title">Terminal</span>
  </div>
  <pre class="terminal-body"><code>$ claude /orc:install</code></pre>
</div>
```

```css
.terminal {
  background: var(--gray-950);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  overflow: hidden;
}
.terminal-chrome {
  background: var(--color-bg-surface);
  padding: 8px 12px;
  display: flex;
  align-items: center;
  gap: 6px;
}
.dot { width: 10px; height: 10px; border-radius: 50%; }
.dot.red { background: #FF5F56; }
.dot.yellow { background: #FFBD2E; }
.dot.green { background: #27C93F; }
.terminal-title {
  font-family: var(--font-mono);
  font-size: 12px;
  color: var(--color-text-muted);
  margin-left: 8px;
}
.terminal-body {
  padding: 16px 20px;
  font-family: var(--font-mono);
  font-size: 14px;
  color: var(--color-text-primary);
  line-height: 1.6;
  overflow-x: auto;
}
```

---

## Shared Components

### Atoms

- **Badge**: pill-shaped, `--amber-dim` background, `--amber` text, `--radius-full`
- **Dot indicators**: 10px circles for terminal chrome (red/yellow/green)
- **Divider**: 1px `var(--color-border)`, full-width

### Molecules

- **Button (primary)**: `--amber` background, `--gray-950` text, `--radius-sm`, hover lightens
- **Button (secondary)**: transparent, `--color-border` border, `--color-text-primary` text
- **Terminal block**: macOS window chrome + monospace code area
- **Copy button**: positioned inside terminal/code blocks, copies text to clipboard
- **Feature card**: elevated surface with icon + title + description

### Organisms

- **Nav**: sticky, transparent → `--color-bg-surface` on scroll, logo left, CTA right
- **Hero**: centered heading + tagline + terminal mockup + install CTA
- **Feature grid**: 2-column (mobile: 1-column) CSS grid of feature cards
- **Install section**: terminal block with copy-to-clipboard

---

## CSS Setup

Single `styles.css` file with CSS custom properties. No build step, no preprocessor.

```css
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

:root {
  color-scheme: dark;

  /* Primitives */
  --gray-950: #0D0D0D;
  --gray-900: #161618;
  --gray-850: #1E1E20;
  --gray-800: #2A2A2C;
  --gray-700: #3A3A3C;
  --gray-500: #636366;
  --gray-400: #8A8A8A;
  --gray-200: #C7C7C7;
  --gray-100: #E8E6E3;
  --white: #FAFAFA;

  --amber: #E8A04A;
  --amber-light: #F0C078;
  --amber-dim: rgba(232, 160, 74, 0.15);
  --green: #4ADE80;
  --red: #F87171;

  /* Semantic */
  --color-bg-base: var(--gray-950);
  --color-bg-surface: var(--gray-900);
  --color-bg-elevated: var(--gray-850);
  --color-border: var(--gray-800);
  --color-border-subtle: var(--gray-700);
  --color-text-primary: var(--gray-100);
  --color-text-muted: var(--gray-400);
  --color-text-heading: var(--white);
  --color-accent: var(--amber);
  --color-accent-hover: var(--amber-light);
  --color-accent-bg: var(--amber-dim);

  /* Typography */
  --font-sans: 'Inter', system-ui, -apple-system, sans-serif;
  --font-mono: 'JetBrains Mono', 'Fira Code', monospace;

  /* Spacing */
  --radius-sm: 4px;
  --radius-md: 8px;
  --radius-lg: 12px;
  --radius-full: 9999px;
}

body {
  background: var(--color-bg-base);
  color: var(--color-text-primary);
  font-family: var(--font-sans);
  font-size: 16px;
  line-height: 1.6;
  -webkit-font-smoothing: antialiased;
}
```

---

## Shadows & Effects

| Class | Value | Usage |
|-------|-------|-------|
| `shadow-card` | `0 2px 8px rgba(0,0,0,0.3)` | Subtle card elevation |
| `shadow-elevated` | `0 8px 24px rgba(0,0,0,0.4)` | Modals, floating panels |
| `shadow-glow` | `0 0 20px rgba(232,160,74,0.15)` | Amber glow on hero elements |
| `shadow-glow-hover` | `0 0 30px rgba(232,160,74,0.25)` | Intensified glow on hover |

---

## Responsive Breakpoints

| Name | Width | Usage |
|------|-------|-------|
| Mobile | < 640px | Single column, reduced padding |
| Tablet | 640px–960px | Two-column feature grid |
| Desktop | > 960px | Full layout, max-width container |

```css
/* Mobile-first, single breakpoint for simplicity */
@media (min-width: 640px) { /* tablet+ */ }
@media (min-width: 960px) { /* desktop */ }
```

---

## Custom Scrollbar

```css
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: var(--color-bg-base); }
::-webkit-scrollbar-thumb {
  background: var(--gray-700);
  border-radius: var(--radius-full);
}
::-webkit-scrollbar-thumb:hover { background: var(--gray-500); }
```

---

## System-Specific Constraints

- Dark theme only — no light mode toggle
- No build toolchain — static HTML + CSS only (no Tailwind, no SCSS)
- No framework — vanilla HTML, CSS custom properties for theming
- Font loading via Google Fonts CDN — use `display=swap` for performance
- All text must pass WCAG AA contrast (4.5:1 for body, 3:1 for large text)
- Accent amber (#E8A04A) must only be used on `--color-bg-base` or darker — verify contrast before using on lighter surfaces
- Max content width 960px — this is a single-page landing, not a dashboard
