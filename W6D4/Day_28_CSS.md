# Day 28 – CSS3: Units, Custom Properties, Typography and Colour

## 1. CSS units
- `px` is a CSS pixel; `%` is relative to a property-dependent reference.
- `em` in font-size is relative to the parent's font size; for many other properties it refers to the element's own font size.
- `rem` is relative to the root font size. With a 16px root, three nested 1.5em font sizes become 24px, 36px and 54px; 1.5rem stays 24px.
- `vw` and `vh` are percentages of viewport width and height.

## 2. CSS math functions
```css
.panel { width: calc(100% - 2rem); }
.container { width: min(90%, 1200px); margin: 0 auto; }
.section { padding: max(1rem, 2vw); }
h1 { font-size: clamp(1.5rem, 4vw, 3rem); }
```
- `calc()` combines compatible units; `min()` selects the smallest value, `max()` the largest.
- `clamp(minimum, preferred, maximum)` provides bounded fluid sizing.

## 3. Custom properties and design tokens
- Define reusable values with `--name` and access them with `var(--name, fallback)`.
- Global tokens belong in `:root`; custom properties normally inherit and can be overridden locally.
- Centralize colour, spacing and typography to avoid repeated values.

```css
:root {
  --color-navy: #1B3A6B;
  --color-teal: #0F6E56;
  --space-sm: .5rem;
  --space-md: 1rem;
  --space-lg: 2rem;
  --font-body: 'Segoe UI', Arial, sans-serif;
}
nav { background: var(--color-navy); padding: var(--space-md); }
```

## 4. Typography basics
- Font stacks list fallback fonts and end with a generic family.
- Use root-relative sizes for a consistent type scale; `font-weight` controls thickness.
- Unitless `line-height: 1.5` scales with font size; headings can use tighter line height.

## 5. Typography details
- `letter-spacing`, `word-spacing`, `text-align`, `text-decoration` and `text-transform` control presentation.
- `text-transform: uppercase` changes visual casing without changing source text.
- Ellipsis requires constrained width and the three properties below.

```css
.name {
  max-width: 12rem;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
```

## 6. Colours and backgrounds
- Colours can be expressed as named colours, hex, RGB/RGBA and HSL/HSLA; alpha controls transparency.
- `currentColor` references the element's computed text colour.
- `background-color`, `background-image`, `background-size`, `background-position` and `background-repeat` control backgrounds.
- Linear gradients transition along a direction; radial gradients spread from a centre.

```css
.hero { background: linear-gradient(135deg, var(--color-navy), var(--color-teal)); }
.badge { background: radial-gradient(white, #bce5db); }
.button { color: var(--color-teal); border: 1px solid currentColor; }
.overlay { background: rgba(15, 110, 86, .4); }
```

## Practical learning
Created reusable design tokens, responsive headings, consistent typography, truncated gradebook names and gradient backgrounds.
