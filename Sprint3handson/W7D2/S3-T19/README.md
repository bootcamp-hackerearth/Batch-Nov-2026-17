# CSS Grid Layouts – Personal Study Notes

## 1. Introduction to CSS Grid

CSS Grid is a two-dimensional CSS layout system used to arrange elements into rows and columns.

- It helps create structured web page layouts.
- It controls both horizontal and vertical alignment.
- It is useful for dashboards, galleries, cards, and responsive websites.
- It reduces the need for complicated positioning and floating elements.

## 2. Grid Container and Grid Items

- **Grid Container:** The parent element where `display: grid` is applied.
- **Grid Items:** The direct child elements inside the grid container.

Example:

```css
.container {
    display: grid;
}
```

## 3. Defining Columns and Rows

### grid-template-columns

Defines the number and width of columns.

```css
.container {
    display: grid;
    grid-template-columns: 200px 200px 200px;
}
```

### grid-template-rows

Defines the height of rows.

```css
.container {
    display: grid;
    grid-template-rows: 100px 150px;
}
```

## 4. Important CSS Grid Properties

| Property | Purpose |
|---|---|
| `display: grid` | Creates a grid container |
| `grid-template-columns` | Defines column sizes |
| `grid-template-rows` | Defines row sizes |
| `gap` | Adds space between rows and columns |
| `row-gap` | Adds vertical spacing |
| `column-gap` | Adds horizontal spacing |
| `grid-column` | Controls an item's column placement |
| `grid-row` | Controls an item's row placement |
| `justify-items` | Aligns items horizontally |
| `align-items` | Aligns items vertically |
| `place-items` | Combines alignment properties |

## 5. Understanding Grid Units

### fr Unit

The `fr` unit represents a fraction of the available space.

```css
.container {
    display: grid;
    grid-template-columns: 1fr 2fr 1fr;
}
```

The second column receives twice the space of the first and third columns.

### repeat()

Used to repeat column or row definitions.

```css
.container {
    grid-template-columns: repeat(3, 1fr);
}
```

### minmax()

Defines minimum and maximum track sizes.

```css
.container {
    grid-template-columns: repeat(3, minmax(150px, 1fr));
}
```

## 6. Grid Item Placement

Grid items can occupy multiple rows or columns.

```css
.header {
    grid-column: 1 / 4;
}

.sidebar {
    grid-row: 2 / 4;
}
```

- `grid-column` controls horizontal placement.
- `grid-row` controls vertical placement.
- Grid lines determine where an item starts and ends.

## 7. Responsive CSS Grid

CSS Grid makes responsive layouts easier.

### auto-fit and minmax()

```css
.container {
    display: grid;
    grid-template-columns: repeat(
        auto-fit,
        minmax(200px, 1fr)
    );
    gap: 20px;
}
```

- `auto-fit` adjusts the number of columns based on available space.
- `minmax()` maintains a minimum and maximum column size.
- The layout automatically adapts to different screen sizes.

## 8. CSS Grid vs Flexbox

| CSS Grid | Flexbox |
|---|---|
| Two-dimensional layout | One-dimensional layout |
| Controls rows and columns | Controls a row or column |
| Suitable for page layouts | Suitable for navigation bars |
| Manages complex layouts | Manages component alignment |

## 9. Advantages of CSS Grid

1. Creates structured layouts easily.
2. Supports rows and columns together.
3. Makes responsive design simpler.
4. Reduces complicated CSS positioning.
5. Provides better control over spacing and alignment.

## 10. Personal Learning Summary

From this topic, I learned that CSS Grid is a powerful layout system for creating modern web pages using rows and columns.

I understood:
- How to create a grid container.
- How to define rows and columns.
- How to use `fr`, `repeat()`, and `minmax()`.
- How to position grid items.
- How to create responsive layouts using `auto-fit`.
- The differences between CSS Grid and Flexbox.

**Conclusion:** CSS Grid helps build clean, organized, flexible, and responsive web page layouts. These concepts will be useful when developing dashboards, card layouts, and complete website interfaces.