# S3-T19 – CSS Grid Layouts

## What is CSS Grid?
CSS Grid is a CSS layout system used to arrange elements in rows and columns.

## Why is it used?
- To create page layouts.
- To arrange items in rows and columns.
- To control spacing between items.
- To make layouts responsive.

## Important terms
- `display: grid` – creates a grid container.
- Grid container – the parent element.
- Grid items – the child elements inside the container.
- `grid-template-columns` – sets the number and size of columns.
- `grid-template-rows` – sets the size of rows.
- `gap` – adds space between rows and columns.
- `fr` – represents a fraction of the available space.

## Simple example

```html
<div class="dashboard">
    <div>Assets</div>
    <div>Alerts</div>
    <div>Work Orders</div>
</div>
```

```css
.dashboard {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 15px;
}
```

## Where CSS Grid is used in MFG-CP-05
CSS Grid can be used to arrange dashboard cards for assets, alerts, work orders and sensor health in rows and columns.

## My understanding
1. CSS Grid arranges items in rows and columns.
2. The parent element is the grid container.
3. The child elements are called grid items.
4. `grid-template-columns` controls the columns.
5. `gap` adds space between grid items.

