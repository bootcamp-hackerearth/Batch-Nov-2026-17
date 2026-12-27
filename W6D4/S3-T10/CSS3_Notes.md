# S3-T10 – CSS3 Selectors & Box Model

## 1. What is CSS3?

CSS is used to style HTML pages. It controls colours, fonts, spacing, borders and layout.

## 2. CSS Selectors

Selectors are used to choose HTML elements that we want to style.

| Selector | Example | Purpose |
|---|---|---|
| Element | `p` | Selects all paragraph elements. |
| Class | `.title` | Selects elements with class `title`. |
| ID | `#header` | Selects the element with ID `header`. |
| Universal | `*` | Selects all elements. |
| Group | `h1, p` | Selects all headings and paragraphs. |

### Example

```css
p {
    color: blue;
}

.title {
    font-size: 24px;
}

#header {
    background-color: lightgray;
}
```

## 3. CSS Box Model

The CSS box model describes how space around an HTML element is calculated.

It has four parts:

1. **Content** – Text or image inside the element.
2. **Padding** – Space between content and border.
3. **Border** – Line around the padding and content.
4. **Margin** – Space outside the border.

### Example

```css
.box {
    width: 200px;
    padding: 20px;
    border: 2px solid black;
    margin: 10px;
}
```

## 4. Box Sizing

The `box-sizing` property controls how the width and height of an element are calculated.

```css
* {
    box-sizing: border-box;
}
```

With `border-box`, the declared width includes content, padding and border.

## 5. Personal Notes

- CSS is used to style HTML pages.
- Selectors choose which HTML elements receive styles.
- A class selector starts with a dot (`.`).
- An ID selector starts with a hash (`#`).
- The box model contains content, padding, border and margin.
- Padding is inside the border; margin is outside the border.
- `box-sizing: border-box` makes sizing easier to manage.

## 6. Hands-on Practice

1. Create an `index.html` file.
2. Add a heading and two paragraphs.
3. Add an element selector to change paragraph colour.
4. Add a class selector to style the heading.
5. Add an ID selector to style a section.
6. Create a box with width, padding, border and margin.
7. Open the page in a browser and check the styles.


