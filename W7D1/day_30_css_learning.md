# Day 30 – CSS Grid, Positioning and Responsive Design

## 1. CSS Grid

CSS Grid is a two-dimensional layout system used to arrange elements in rows and columns.

- `display: grid` creates a grid container.
- `grid-template-columns` defines column sizes.
- `grid-template-rows` defines row sizes.
- `fr` represents a fraction of available space.
- `repeat()` repeats track sizes.
- `gap` provides spacing between grid items.
- `auto-fit` fits as many columns as possible.
- `minmax()` defines minimum and maximum track sizes.

```css
.card-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: var(--space-md);
}
```

This creates a responsive card grid without requiring media queries.

## 2. Grid Areas and Item Placement

- `grid-template-areas` defines named regions of a layout.
- `grid-area` assigns an element to a named region.
- `grid-column` and `grid-row` control item placement using grid lines.
- `span` allows an item to occupy multiple tracks.
- `justify-items` aligns items horizontally within cells.
- `align-items` aligns items vertically within cells.
- `place-items` combines both alignment properties.

```css
.page-layout {
    display: grid;
    grid-template-columns: 250px 1fr;
    grid-template-rows: auto 1fr auto;
    grid-template-areas:
        "header header"
        "sidebar content"
        "footer footer";
}
header { grid-area: header; }
nav.sidebar { grid-area: sidebar; }
main { grid-area: content; }
footer { grid-area: footer; }
.featured-card { grid-column: span 2; }
```

## 3. Grid vs Flexbox

| CSS Grid | Flexbox |
| --- | --- |
| Two-dimensional layout | One-dimensional layout |
| Controls rows and columns together | Controls a row or column |
| Layout-driven | Content-driven |
| Suitable for page structure | Suitable for navigation, buttons and card rows |

Grid and Flexbox can be combined by using Grid for the outer page structure and Flexbox inside individual regions.

## 4. CSS Positioning

| Position | Description |
| --- | --- |
| `static` | Default positioning in normal document flow. |
| `relative` | Offsets an element from its normal position while retaining its space. |
| `absolute` | Removes an element from normal flow and can anchor it to a positioned ancestor. |
| `fixed` | Typically positions an element relative to the viewport. |
| `sticky` | Remains in flow until a scrolling threshold is reached. |

The `top`, `right`, `bottom` and `left` properties control offsets. `z-index` controls stacking order within the relevant stacking context.

```css
header {
    position: sticky;
    top: 0;
}
.fab {
    position: fixed;
    bottom: 24px;
    right: 24px;
}
.modal-overlay {
    position: fixed;
    inset: 0;
    z-index: 100;
    background: rgba(0, 0, 0, 0.5);
}
.modal-content {
    position: relative;
    z-index: 101;
    background: white;
}
```

## 5. Responsive Design

Mobile-first design starts with styles for small screens and adds layout changes for larger screens using `min-width` media queries.

```css
.page-layout {
    display: grid;
    grid-template-columns: 1fr;
    grid-template-areas: "header" "content" "sidebar" "footer";
}
@media (min-width: 768px) {
    .page-layout {
        grid-template-columns: 250px 1fr;
        grid-template-areas:
            "header header"
            "sidebar content"
            "footer footer";
    }
}
```

### Standard media query breakpoints

| Width | Device category |
| --- | --- |
| 640px | Small tablets |
| 768px | Tablets |
| 1024px | Small desktops |
| 1280px | Large desktops |

- Use `min()`, `clamp()` and `auto-fit` for fluid layouts.
- Use `margin-inline: auto` to centre containers horizontally.
- Use browser DevTools device emulation to test at 375px, 768px, 1024px and 1280px.
- Check overflow, readability and touch targets.

### Fluid containers and dark mode

```css
.container {
    width: min(90%, 1200px);
    margin-inline: auto;
}
@media (prefers-color-scheme: dark) {
    :root {
        --color-bg: #111827;
        --color-text: #F3F4F6;
    }
}
```

`prefers-color-scheme` allows styles to respond to the user's colour scheme preference by updating custom property values.

## 6. CSS Transitions

Transitions make changes to CSS properties smooth rather than instantaneous.

Syntax: `transition: property duration timing-function;`

```css
button {
    background: var(--color-teal);
    transition: background-color 0.2s ease, transform 0.1s ease;
}
button:hover { background: var(--color-navy); }
button:active { transform: translateY(1px); }
a { transition: color 0.15s ease; }
```

Specify individual properties rather than using `transition: all` to avoid unintended effects and layout shifts.

## 7. Consistent Form Styling and Accessibility

- Style `input`, `select`, `textarea` and `label` consistently.
- Reuse CSS custom properties for spacing and colours.
- Preserve `:focus-visible` outlines for keyboard navigation.

```css
input, select, textarea {
    width: 100%;
    padding: var(--space-sm);
    border: 1px solid var(--color-border);
    border-radius: 4px;
    font-size: 1rem;
}
input:focus-visible, select:focus-visible, textarea:focus-visible {
    outline: 2px solid var(--color-teal);
    outline-offset: 2px;
}
label {
    display: block;
    margin-bottom: var(--space-xs);
    font-weight: 700;
}
```

The examples reuse design tokens introduced on Day 28.

