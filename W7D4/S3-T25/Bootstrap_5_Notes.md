# S3-T25 – Bootstrap 5: Setup, Grid & Utilities

## What is Bootstrap 5?
Bootstrap 5 is a CSS framework used to build responsive webpages with ready-made classes and components.

## Why is it used?
- To create responsive layouts easily.
- To reduce the amount of custom CSS.
- To arrange content using rows and columns.
- To apply common styles using utility classes.

## Important terms
- **CDN** – a link used to load Bootstrap files from the internet.
- **Container** – holds and aligns page content.
- **Row** – creates a horizontal group in the Bootstrap grid.
- **Column** – holds content inside a row.
- **Breakpoints** – screen sizes where the layout changes.
- **Utility classes** – ready-made classes for spacing, colours, text and display.

## Simple example

```html
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">

<div class="container">
    <div class="row">
        <div class="col-md-6 p-3 bg-light">
            Assets
        </div>
        <div class="col-md-6 p-3 bg-secondary text-white">
            Alerts
        </div>
    </div>
</div>
```

## Where Bootstrap is used in MFG-CP-05
Bootstrap can be used to create the layout for the asset, alert, work order and sensor health pages. Grid classes can arrange the content, and utility classes can add spacing, colours and text styles.

## My understanding
1. Bootstrap 5 is a framework that helps build responsive webpages.
2. A container holds the page content.
3. Rows and columns are used to arrange content.
4. Breakpoints help the layout adjust to different screen sizes.
5. Utility classes apply styles without writing extra CSS.

