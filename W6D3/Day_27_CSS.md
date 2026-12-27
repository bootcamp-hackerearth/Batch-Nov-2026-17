# Day 27 – CSS3: Cascade, Selectors and Box Model

## 1. Cascade and inheritance
- CSS resolves conflicting declarations through origin and importance, specificity and source order (among other cascade criteria).
- For ordinary author rules in the same layer, inline styles outrank ID selectors, then class/attribute/pseudo-class selectors, then type/pseudo-element selectors.
- Equal specificity is resolved by the later declaration. `!important` changes cascade priority and should not be a routine fix.
- Text properties such as color and font-family generally inherit; margins, borders and padding generally do not.

```css
p { color: blue; }
.intro { color: green; }
#message { color: red; }
```
An element matching all three rules is red regardless of their order under these conditions.

## 2. Selectors
- Type: `nav`; class: `.card`; ID: `#main-content`; universal: `*`.
- Attribute selectors: `input[required]`, `input[type="email"]`.
- Prefer reusable classes for styling; reserve IDs for unique landmarks.

## 3. Pseudo-classes and pseudo-elements
- State selectors: `:hover`, `:focus-visible`, `:checked`, `:disabled`.
- Structural selectors: `:first-child`, `:last-child`, `:nth-child(2n)`.
- `::before` and `::after` generate decorative content using `content`.

```css
a:hover { text-decoration: underline; }
:focus-visible { outline: 2px solid teal; outline-offset: 2px; }
.required::after { content: " *"; color: red; }
```

## 4. Combinators
- `nav a`: descendants at any depth.
- `nav > ul`: direct children only.
- `h2 + p`: immediately following sibling.
- `h2 ~ p`: subsequent matching siblings.

## 5. Box model
- Every box has content, padding, border and margin, from inside to outside.
- `content-box`: declared width excludes padding and border.
- `border-box`: declared width includes padding and border; margin remains outside.
- Example: width 300px, padding 20px on each side and border 2px on each side produces 344px with content-box and 300px with border-box.
- Four-value shorthand follows top, right, bottom, left.

## 6. Margin collapsing, overflow and reset
- Adjacent positive vertical margins of normal-flow block elements can collapse to the larger margin; flex and grid item margins do not collapse with each other.
- `overflow: visible`, `hidden`, `scroll`, `auto` control excess content; `overflow-x: auto` allows horizontal scrolling when needed.
- Outlines do not occupy layout space, unlike borders.

```css
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
body { font-family: Arial, sans-serif; line-height: 1.5; }
.table-wrapper { overflow-x: auto; }
table { border-collapse: collapse; width: 100%; }
```


