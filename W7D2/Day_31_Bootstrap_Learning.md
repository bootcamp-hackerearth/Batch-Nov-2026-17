# Day 31 — Bootstrap 5: Grid System and Utility Classes

## 1. Introduction to Bootstrap

Bootstrap is a CSS and JavaScript framework that provides a responsive 12-column grid, reusable components and utility classes. It speeds up frontend development without replacing the need to understand CSS. Bootstrap 5 does not require jQuery, unlike Bootstrap 4.

### Loading Bootstrap using a CDN

```html
<head>
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="stylesheet" href="styles.css">
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css">
</head>
<body>
  <!-- Page content -->
  <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
</body>
```

The Day 31 assignment requires custom CSS to load first. When otherwise equivalent declarations compete, the later stylesheet generally wins. The JavaScript bundle includes Popper. The viewport meta tag enables appropriate mobile viewport sizing. Use DevTools > Network to verify resource loading.

## 2. Bootstrap Grid System

Bootstrap's grid is built on Flexbox. Each row can be divided into 12 columns.

| Class | Purpose |
|---|---|
| `container` | Responsive, centred container with breakpoint-dependent maximum widths |
| `container-fluid` | Full-width container |
| `row` | Flex container that allows columns to wrap |
| `col` | Shares available space equally |
| `col-auto` | Sizes a column to its content |
| `col-4` | Occupies 4/12 of the row |
| `col-8` | Occupies 8/12 of the row |

```html
<div class="container">
  <div class="row">
    <aside class="col-12 col-md-4">Sidebar</aside>
    <main class="col-12 col-md-8">Condition monitoring</main>
  </div>
</div>
```

On mobile, both sections occupy the full row. From 768px, the sidebar occupies one-third and the main section two-thirds.

Approximate CSS equivalent (excluding Bootstrap's container widths and gutters):

```css
.row { display: flex; flex-wrap: wrap; }
.sidebar, .main { width: 100%; }
@media (min-width: 768px) {
  .sidebar { flex: 0 0 auto; width: 33.333333%; }
  .main { flex: 0 0 auto; width: 66.666667%; }
}
```

## 3. Breakpoints, Offsets, Ordering and Gutters

Bootstrap uses mobile-first breakpoints: a breakpoint class applies from its minimum width upwards until another applicable class overrides it.

| Prefix | Minimum width |
|---|---:|
| No prefix (xs) | 0px |
| `sm` | 576px |
| `md` | 768px |
| `lg` | 992px |
| `xl` | 1200px |
| `xxl` | 1400px |

`col-12 col-md-6 col-lg-4` means full width below 768px, half width from 768px, and one-third from 992px.

### Offset

```html
<div class="row">
  <div class="col-12 col-md-8 offset-md-2">Centred summary</div>
</div>
```

The offset adds two empty column widths on the starting side from the medium breakpoint. With an eight-column element, this leaves two column widths on each side.

### Responsive ordering

```html
<div class="row">
  <div class="col-12 col-md-4 order-md-last">A</div>
  <div class="col-12 col-md-4">B</div>
  <div class="col-12 col-md-4 order-md-first">C</div>
</div>
```

Mobile displays A, B, C; medium and larger screens display C, B, A. Visual order does not change DOM or keyboard navigation order, so avoid reordering that makes the reading sequence confusing.

### Gutters

- `g-3`: horizontal and vertical gutters of 1rem.
- `gx-4`: horizontal gutter of 1.5rem.
- `gy-2`: vertical gutter of 0.5rem.

Gutters serve a similar purpose to CSS gap, but Bootstrap implements grid gutters using column padding and row margins rather than simply setting `gap`.

## 4. Typography and Content

| Class | Purpose |
|---|---|
| `h1`–`h6` | Heading appearance without changing HTML semantics |
| `display-1`–`display-6` | Large display headings |
| `lead` | Larger introductory paragraph |
| `text-center` | Centre text |
| `text-md-start` | Start-align text from the medium breakpoint |
| `text-uppercase` | Uppercase text |
| `list-unstyled` | Remove default list bullets and padding |
| `list-inline` / `list-inline-item` | Display list items inline |
| `blockquote` / `blockquote-footer` | Style quotations and attribution |

```html
<h1 class="display-4">Predictive Maintenance</h1>
<p class="lead">Monitor assets and identify potential failures.</p>
<p class="h4">12 active assets</p>
<h2>Monitored indicators</h2>
<p class="text-uppercase">Monitoring status</p>
<ul class="list-unstyled">
  <li>Vibration</li>
  <li>Temperature</li>
</ul>
```

The paragraph with `h4` remains a paragraph in the document structure. Actual headings should be selected according to semantic hierarchy, not visual size.

## 5. Colour and Spacing Utilities

Bootstrap provides contextual colours: primary, secondary, success, danger, warning, info, light and dark.

```html
<p class="text-danger">Vibration exceeds threshold.</p>
<p class="text-success">Sensor reading received.</p>
<div class="bg-primary text-white p-4">Maintenance dashboard</div>
<div class="text-danger border border-danger rounded p-3">
  High temperature detected.
</div>
```

`text-*` sets text colour, `bg-*` sets background colour, `border-*` sets border colour (use `border` to create the border), and `rounded` applies a border radius. The example uses utilities rather than the Bootstrap alert component.

### Spacing syntax

`{property}{side}-{size}`

- Property: `m` = margin, `p` = padding.
- Side: `t` = top, `b` = bottom, `s` = start, `e` = end, `x` = horizontal, `y` = vertical; no side means all sides.

| Size | Value |
|---|---|
| 0 | 0 |
| 1 | 0.25rem |
| 2 | 0.5rem |
| 3 | 1rem |
| 4 | 1.5rem |
| 5 | 3rem |
| auto | Automatic margin (not padding) |

| Utility | CSS equivalent (left-to-right layout) |
|---|---|
| `m-3` | `margin: 1rem` |
| `p-3` | `padding: 1rem` |
| `mt-2` | `margin-top: 0.5rem` |
| `mb-4` | `margin-bottom: 1.5rem` |
| `px-4` | Left and right padding: 1.5rem |
| `py-2` | Top and bottom padding: 0.5rem |
| `ms-auto` | `margin-left: auto` |

```html
<div class="d-flex">
  <span>Asset A-101</span>
  <span class="ms-auto">Needs review</span>
</div>
```

The automatic start margin consumes available horizontal space and pushes the review status to the right in a left-to-right flex row.

## 6. Sizing, Display, Flex and Position Utilities

| Utility | CSS equivalent / purpose |
|---|---|
| `w-100` | `width: 100%` |
| `h-50` | `height: 50%` |
| `mw-100` | `max-width: 100%` |
| `vw-100` | `width: 100vw` |
| `min-vh-100` | `min-height: 100vh` |
| `d-none` | `display: none` |
| `d-flex` | `display: flex` |
| `d-md-flex` | Flex display from 768px |
| `d-md-block` | Block display from 768px |
| `d-lg-none` | Hidden from 992px |
| `justify-content-between` | `justify-content: space-between` |
| `align-items-center` | `align-items: center` |
| `flex-wrap` | `flex-wrap: wrap` |
| `gap-3` | `gap: 1rem` |
| `position-relative` | `position: relative` |
| `position-absolute` | `position: absolute` |
| `shadow` | Predefined box shadow |

### Rebuilding a navbar

```html
<nav class="d-flex justify-content-between align-items-center">
  <span>Maintenance</span>
  <a href="#">Home</a>
</nav>
<div class="d-none d-md-flex">
  <label for="search">Search assets</label>
  <input id="search" type="search">
</div>
<section class="min-vh-100">
  <h2>Live monitoring overview</h2>
  <img src="monitor.svg" class="w-100" alt="Illustrative sensor trend">
</section>
```

The navbar utilities correspond to `display: flex`, `justify-content: space-between` and `align-items: center`. The search field is hidden below 768px. The image fills its container width, and the section is at least one viewport high.

## 7. Bootstrap Grid vs CSS Grid

Bootstrap's row/column grid is Flexbox-based and is useful for responsive content rows, forms and cards. CSS Grid is two-dimensional and is often more suitable for a page skeleton containing a header, sidebar, content and footer. Both can coexist in the same project.

## Key Takeaways

- Bootstrap provides ready-made class names for familiar CSS concepts.
- Responsive classes reduce the need to write custom media queries.
- Visual styling and semantic HTML structure are separate decisions.
- Utility classes improve consistency, but long class lists can reduce HTML readability.
- Custom CSS remains useful for project-specific design and layouts.

