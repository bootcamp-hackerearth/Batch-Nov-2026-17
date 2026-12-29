# S3-T16 – Flexbox Layouts

## What is Flexbox?
Flexbox is a CSS layout method used to arrange items in a row or column. It helps create flexible and responsive layouts.

## Why is it used?
- To align items easily.
- To add space between items.
- To arrange items in rows or columns.
- To make layouts adjust to different screen sizes.

## Important terms
- `display: flex` – turns an element into a flex container.
- Flex container – the parent element.
- Flex items – the child elements inside the container.
- `flex-direction` – sets the direction as row or column.
- `justify-content` – aligns items along the main axis.
- `align-items` – aligns items along the cross axis.
- `gap` – adds space between items.
- `flex-wrap` – allows items to move to the next line.

## Simple example

```html
<div class="menu">
    <a href="#">Assets</a>
    <a href="#">Alerts</a>
    <a href="#">Work Orders</a>
</div>
```

```css
.menu {
    display: flex;
    flex-direction: row;
    align-items: center;
    gap: 20px;
}
```

## Where Flexbox is used in MFG-CP-05
Flexbox can be used to arrange the navigation links in the header and align items such as page headings, buttons, and filter controls.

## My understanding
1. Flexbox helps arrange elements in a row or column.
2. The parent is called the flex container.
3. The child elements are called flex items.
4. `justify-content`, `align-items`, and `gap` help control alignment and spacing.
5. Flexbox helps make the MFG-CP-05 pages neat and responsive.

