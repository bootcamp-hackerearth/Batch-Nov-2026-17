# Flexbox Layouts – Personal Study Notes

## 1. What is Flexbox?

Flexbox (Flexible Box Layout) is a CSS layout model used to arrange elements inside a container in rows or columns.

**Main purpose:**
- Align elements horizontally and vertically.
- Distribute available space.
- Create responsive layouts.
- Control the size and position of elements.

## 2. Flex Container and Flex Items

- **Flex Container:** Parent element where `display: flex` is applied.
- **Flex Items:** Direct child elements inside the flex container.

Example:

```css
.container {
    display: flex;
}
```

## 3. Main Axis and Cross Axis

Flexbox works using two axes:

- **Main Axis:** Direction in which flex items are arranged.
- **Cross Axis:** Perpendicular direction to the main axis.

By default, the main axis is horizontal.

## 4. Important Flexbox Properties

### A. Properties for Flex Container

| Property | Purpose |
|---|---|
| display: flex | Enables Flexbox |
| flex-direction | Sets row or column direction |
| justify-content | Aligns items along main axis |
| align-items | Aligns items along cross axis |
| flex-wrap | Allows items to move to another line |
| align-content | Controls spacing between multiple flex lines |
| gap | Adds space between items |

### B. flex-direction

Controls the direction of flex items.

```css
flex-direction: row;
flex-direction: row-reverse;
flex-direction: column;
flex-direction: column-reverse;
```

### C. justify-content

Controls alignment along the main axis.

```css
justify-content: flex-start;
justify-content: center;
justify-content: flex-end;
justify-content: space-between;
justify-content: space-around;
justify-content: space-evenly;
```

### D. align-items

Controls alignment along the cross axis.

```css
align-items: stretch;
align-items: center;
align-items: flex-start;
align-items: flex-end;
align-items: baseline;
```

### E. flex-wrap

Controls whether items remain on one line or wrap.

```css
flex-wrap: nowrap;
flex-wrap: wrap;
flex-wrap: wrap-reverse;
```

### F. gap

Adds spacing between flex items.

```css
.container {
    display: flex;
    gap: 20px;
}
```

## 5. Properties for Flex Items

| Property | Purpose |
|---|---|
| flex-grow | Controls how much an item expands |
| flex-shrink | Controls how much an item shrinks |
| flex-basis | Defines the initial item size |
| align-self | Overrides individual item alignment |
| order | Changes visual display order |

Example:

```css
.item {
    flex-grow: 1;
    flex-shrink: 1;
    flex-basis: 200px;
}
```

## 6. Flex Shorthand

The `flex` property combines three properties:

```css
.item {
    flex: 1 1 200px;
}
```

- First value: flex-grow
- Second value: flex-shrink
- Third value: flex-basis

## 7. Common Flexbox Layout Patterns

1. Navigation bar – Arrange menu items horizontally.
2. Card layout – Display cards in a row.
3. Sidebar layout – Place sidebar beside main content.
4. Centered hero section – Center content horizontally and vertically.
5. Responsive layout – Wrap items when screen space decreases.

## 8. Common Mistakes

- Applying Flexbox properties without `display: flex`.
- Confusing the main axis with the cross axis.
- Using `justify-content` when `align-items` is required.
- Forgetting `flex-wrap` for responsive layouts.
- Applying container properties directly to the wrong element.

## 9. Important Points to Remember

- Flexbox is a one-dimensional layout system.
- Grid is generally used for two-dimensional layouts.
- `justify-content` controls the main axis.
- `align-items` controls the cross axis.
- `flex-wrap: wrap` helps create responsive layouts.
- `gap` is useful for consistent spacing.
- Flexbox can reduce the need for floats and positioning hacks.



**Conclusion:** Flexbox makes it easier to create flexible, organized and responsive web page layouts using CSS.