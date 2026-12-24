# Week 6 Day 4 - CSS3 Core: Selectors and Box Model

## Task ID: S3-T10

## 1. CSS and Selectors

CSS stands for Cascading Style Sheets.
It is used to control the appearance and layout of HTML elements.

CSS selectors identify which HTML elements should be styled.

Types of selectors:
- Element selector: h1, p, input
- Class selector: .card
- ID selector: #registration-title
- Attribute selector: input[type="email"]
- Universal selector: *
- Group selector: h1, h2

An external CSS file can be connected to HTML using the link tag.

## 2. CSS Box Model

Every HTML element is treated as a rectangular box.

The CSS box model consists of:
- Content: Actual text or information.
- Padding: Space between content and border.
- Border: Boundary surrounding the element.
- Margin: Space outside the border.

The box model helps maintain consistent spacing and layout.

## 3. Box Sizing

By default, padding and border can increase the total
width of an element.

The border-box property includes padding and border
within the specified width and height.

Example:

* {
    box-sizing: border-box;
}

## 4. CSS Units

The rem unit is relative to the root element's font size.

If the root font size is 16px:
- 1rem = 16px
- 0.5rem = 8px
- 2rem = 32px

Using rem helps maintain consistent and scalable spacing.

## 5. Display Property

The display property controls how an element is displayed.

- display: block - Displays an element as a block.
- display: inline - Displays an element inline.
- display: inline-block - Displays an inline element
  while allowing width and height.
- display: none - Hides an element from the layout.

## Application in MFG-CP-05

CSS selectors can be used to style asset information,
alert cards, headings, buttons and input fields.

The box model helps provide consistent spacing between
asset cards and maintenance information.

The display property can be used to show or hide
status messages.