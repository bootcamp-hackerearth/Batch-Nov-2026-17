# S3-T13 – CSS Typography, Positioning & Variables

## 1. CSS Typography

CSS typography controls how text looks on a webpage.

Common properties:

| Property | Purpose |
|---|---|
| `font-family` | Sets the font style. |
| `font-size` | Sets the text size. |
| `font-weight` | Makes text normal or bold. |
| `font-style` | Makes text normal or italic. |
| `text-align` | Aligns text left, right or center. |
| `line-height` | Sets the space between lines. |

Example:

```css
h1 {
    font-family: Arial, sans-serif;
    font-size: 2rem;
    font-weight: bold;
    text-align: center;
}
```

## 2. CSS Positioning

The `position` property controls where an element is placed on a webpage.

| Value | Purpose |
|---|---|
| `static` | Default position. |
| `relative` | Positions the element relative to its normal position. |
| `absolute` | Positions the element relative to its nearest positioned ancestor. |
| `fixed` | Keeps the element in the same place on the screen while scrolling. |
| `sticky` | Acts like relative until a scroll position is reached, then sticks. |

Example:

```css
.box {
    position: relative;
    top: 10px;
    left: 20px;
}
```

## 3. CSS Variables

CSS variables store values that can be reused in different CSS rules.

They are created using `--` and accessed using `var()`.

Example:

```css
:root {
    --main-color: blue;
    --text-size: 18px;
}

h1 {
    color: var(--main-color);
    font-size: var(--text-size);
}
```

## 4. Personal Notes

- Typography controls the appearance of text.
- `font-size` changes text size.
- `font-family` changes the font.
- `text-align` controls text alignment.
- The `position` property controls element placement.
- CSS variables store reusable values.
- CSS variables are declared using `--` and used with `var()`.

## 5. Hands-on Practice

1. Create an `index.html` file.
2. Add a heading and paragraph.
3. Use CSS typography properties to style the text.
4. Create a box and try `relative` positioning.
5. Create a CSS variable for the main colour.
6. Use the variable to style the heading and button.
7. Open the page in a browser and check the result.


