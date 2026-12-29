# Week 7 Day 1 - CSS Flexbox Layouts

## Task ID: S3-T16

## 1. CSS Flexbox

Flexbox stands for Flexible Box Layout.

It is a one-dimensional CSS layout system used
to arrange elements in rows or columns.

Flexbox helps align elements, distribute available
space and create flexible layouts.

## 2. Flex Container and Flex Items

A flex container is a parent element with
display: flex.

The direct children of the container become
flex items.

Example:

.container {
    display: flex;
}

## 3. Flex Direction and Alignment

- flex-direction: Defines the direction of flex items.
- justify-content: Aligns items along the main axis.
- align-items: Aligns items along the cross axis.

Common justify-content values:
- flex-start
- flex-end
- center
- space-between
- space-around
- space-evenly

## 4. Flex Wrap and Gap

The flex-wrap property allows flex items to move
to the next row when there is insufficient space.

The gap property defines spacing between flex items.

Example:

.container {
    display: flex;
    flex-wrap: wrap;
    gap: 1rem;
}

## 5. Flex Item Properties

- flex-grow: Controls how items occupy available space.
- flex-shrink: Controls how items shrink.
- flex-basis: Defines the initial size of a flex item.

When three items have equal zero flex-basis values
and flex-grow values of 1, 2 and 1, the middle
item receives twice the available width of either
side item.

## Application in MFG-CP-05

Flexbox can be used to arrange navigation links,
action buttons, asset cards and status information.

It can help create flexible layouts that adapt
to different screen widths.