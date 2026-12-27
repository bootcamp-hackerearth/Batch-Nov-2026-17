# Day 29 – CSS3 Layouts: Flexbox

## 1. Flex containers and direction
- `display: flex` makes direct children flex items; `inline-flex` creates an inline-level flex container.
- Flexbox is a one-dimensional layout system.
- `flex-direction`: row, row-reverse, column, column-reverse.
- Main axis follows direction; cross axis is perpendicular. In a typical horizontal writing mode, row is horizontal and column is vertical.

## 2. Wrapping
- `flex-wrap: nowrap` keeps items on one line; `wrap` creates new lines as needed; `wrap-reverse` reverses cross-axis line stacking.
- `flex-flow` combines direction and wrapping.

## 3. Alignment
- `justify-content` distributes items along the main axis: start, end, center, space-between, space-around, space-evenly.
- `align-items` aligns items on the cross axis: stretch, start, end, center, baseline.
- Both set to center produce two-axis centring.

## 4. Gap and align-content
- `gap`, `row-gap` and `column-gap` create consistent spacing without margin exceptions.
- `align-content` distributes wrapped lines along the cross axis when there is extra space; it is distinct from align-items.

## 5. Flex item properties
- `flex-grow` distributes positive free space; `flex-shrink` controls shrinking; `flex-basis` sets the initial main-axis size.
- `flex: 1 1 250px` allows growth and shrinkage from a 250px basis.
- `flex: 1` lets an item take a share of remaining space; `flex: 0 0 250px` fixes its main-axis size.
- `order` changes visual order, not DOM or keyboard reading order; `align-self` overrides individual cross-axis alignment.
- `min-width: 0` can help flexible content shrink without overflow.

## 6. Four practical layout patterns

### Navbar
```css
nav { display: flex; justify-content: space-between; align-items: center; }
.nav-links { display: flex; gap: var(--space-md); flex-wrap: wrap; }
```
### Wrapping card row
```css
.card-row { display: flex; flex-wrap: wrap; gap: var(--space-md); }
.card { flex: 1 1 250px; }
```
### Sidebar and main content
```css
.layout { display: flex; gap: var(--space-lg); }
.sidebar { flex: 0 0 250px; }
.main-content { flex: 1; min-width: 0; }
@media (max-width: 600px) {
  .layout { flex-direction: column; }
  .sidebar { flex: 0 0 auto; }
}
```
### Centred hero
```css
.hero {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  min-height: 60vh;
  text-align: center;
}
```

## Practical learning
Built a navbar, centred badge, responsive trainee cards, fixed sidebar and centred hero using shared design tokens. Used browser DevTools to inspect flex axes and tested layouts at 375px, 768px and 1024px. The exact card count depends on available container width, gaps and item sizing.
