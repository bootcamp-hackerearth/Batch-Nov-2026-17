## 1. CSS Typography

Typography controls the appearance and readability of text.

Important properties:
- font-family: Specifies the font.
- font-size: Controls text size.
- font-weight: Controls text thickness.
- line-height: Controls spacing between lines.
- text-align: Controls text alignment.

A font stack provides alternative fonts when the
preferred font is unavailable.

Example:
font-family: Arial, Helvetica, sans-serif;

## 2. CSS Variables

CSS variables store reusable values such as colours,
font families and spacing.

Variables are declared using -- and accessed using var().

Example:

:root {
    --primary-color: #2563eb;
}

button {
    background-color: var(--primary-color);
}

CSS variables help maintain consistent styling and
make theme management easier.

## 3. CSS Positioning

The position property controls how elements are positioned.

- static: Default document positioning.
- relative: Positioned relative to its normal position.
- absolute: Positioned relative to its nearest positioned ancestor.
- fixed: Positioned relative to the viewport.
- sticky: Stays in normal flow until a scroll threshold is reached.

Sticky positioning can be used for navigation headers.
Absolute positioning can be used for notification badges.

## 4. Pseudo-classes

Pseudo-classes style elements based on their state.

- :hover - When the pointer is over an element.
- :focus - When an element receives focus.
- :focus-visible - When a visible focus indicator is needed.
- :active - While an element is being activated.

## 5. CSS Transitions

Transitions create smooth changes between CSS property values.

Example:

button {
    transition: background-color 0.3s ease;
}

## Application in MFG-CP-05

CSS variables can maintain a consistent colour palette
and font stack across maintenance dashboard pages.

Positioning can be used for sticky navigation headers
and asset health status badges.

Hover and focus styles improve button and link usability.