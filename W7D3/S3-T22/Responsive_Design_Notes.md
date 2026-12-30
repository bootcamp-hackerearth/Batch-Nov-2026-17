# S3-T22 – Responsive Design & Media Queries

## What is responsive design?
Responsive design means making a webpage adjust to different screen sizes, such as mobile, tablet and desktop.

## Why is it used?
- To make pages easy to use on different devices.
- To avoid horizontal scrolling.
- To keep text and content readable.
- To arrange page elements properly on small screens.

## Important terms
- **Media query** – applies CSS rules only when a condition is met.
- **Breakpoint** – the screen width where the layout changes.
- **Viewport** – the visible area of the webpage.
- **Flexible width** – allows elements to resize with the screen.
- **Mobile layout** – a layout arranged for smaller screens.

## Simple example

```css
.container {
    display: flex;
    gap: 15px;
}

@media (max-width: 600px) {
    .container {
        flex-direction: column;
    }
}
```

## Where it is used in MFG-CP-05
Media queries can make the asset, alert and work order pages easier to view on mobile screens. For example, dashboard cards can move into one column on a small screen.

## My understanding
1. Responsive design helps a webpage fit different screen sizes.
2. Media queries apply styles based on screen conditions.
3. Breakpoints are used to change the layout.
4. Flexible layouts help content resize.
5. MFG-CP-05 pages should be usable on mobile, tablet and desktop.


