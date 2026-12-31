# Day 33 -- Bootstrap 5: More Components, JavaScript and Customisation

**Sprint 3 \| Week 7 \| Bootstrap Day 3**

## 1. Setup and learning objectives

Day 33 introduces interactive components, programmatic control and theme customisation.

Load Bootstrap CSS in the head, followed by custom CSS. Load the JavaScript bundle before your own JavaScript, near the end of the body.

``` html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css">
<link rel="stylesheet" href="styles.css">
<!-- Page content goes here -->
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
<script src="app.js"></script>
```

The bundle includes Popper, which positions dropdowns, tooltips and popovers. CDN resources require network access. Examples below are snippets to insert into a page with these dependencies.

## 2. Accordion

An accordion contains expandable sections, useful for FAQs and detailed information. Bootstrap handles opening and closing panels through its JavaScript bundle.

``` html
<div class="accordion" id="faq">
  <div class="accordion-item">
    <h2 class="accordion-header">
      <button class="accordion-button" type="button" data-bs-toggle="collapse"
        data-bs-target="#answer1" aria-expanded="true" aria-controls="answer1">What is a batch?</button>
    </h2>
    <div id="answer1" class="accordion-collapse collapse show" data-bs-parent="#faq">
      <div class="accordion-body">A group of trainees.</div>
    </div>
  </div>
  <div class="accordion-item">
    <h2 class="accordion-header">
      <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse"
        data-bs-target="#answer2" aria-expanded="false" aria-controls="answer2">What is a sprint?</button>
    </h2>
    <div id="answer2" class="accordion-collapse collapse" data-bs-parent="#faq">
      <div class="accordion-body">A fixed period of project work.</div>
    </div>
  </div>
</div>
```

  Class or attribute              Purpose
  ------------------------------- ------------------------------------
  `accordion`                     Groups panels
  `accordion-item`                Individual section
  `accordion-button`              Expand/collapse control
  `accordion-collapse collapse`   Collapsible content
  `show`                          Initially visible panel
  `data-bs-parent`                Closes other panels when one opens

Remove `data-bs-parent` from all panels to allow multiple answers to remain open, useful when comparing information.

## 3. Tabs

Tabs switch between content panels without reloading the page.

``` html
<ul class="nav nav-tabs" role="tablist">
  <li class="nav-item" role="presentation">
    <button id="profile-tab" class="nav-link active" type="button" role="tab"
      data-bs-toggle="tab" data-bs-target="#profile" aria-controls="profile" aria-selected="true">Profile</button>
  </li>
  <li class="nav-item" role="presentation">
    <button id="submissions-tab" class="nav-link" type="button" role="tab"
      data-bs-toggle="tab" data-bs-target="#submissions" aria-controls="submissions" aria-selected="false">Submissions</button>
  </li>
</ul>
<div class="tab-content">
  <div id="profile" class="tab-pane fade show active" role="tabpanel" aria-labelledby="profile-tab" tabindex="0">Alice — Score: 92</div>
  <div id="submissions" class="tab-pane fade" role="tabpanel" aria-labelledby="submissions-tab" tabindex="0">Submission history</div>
</div>
```

`nav-tabs` styles the tab controls; `tab-content` groups panels; `tab-pane` identifies each panel; `active` selects the current tab; `fade` adds a transition. The target must match the panel ID.

## 4. Dropdown and list group

A dropdown displays a menu of actions when clicked.

``` html
<div class="dropdown">
  <button class="btn btn-secondary dropdown-toggle" type="button" data-bs-toggle="dropdown" aria-expanded="false">Actions</button>
  <ul class="dropdown-menu">
    <li><button class="dropdown-item" type="button">Export CSV</button></li>
    <li><button class="dropdown-item" type="button">Print</button></li>
  </ul>
</div>
```

Bootstrap opens the menu but does not implement export or print logic. Those actions require application code.

A list group presents structured information with consistent spacing and states.

``` html
<ul class="list-group">
  <li class="list-group-item active" aria-current="true">Sprint 1</li>
  <li class="list-group-item">Sprint 2</li>
  <li class="list-group-item disabled" aria-disabled="true">Sprint 3</li>
</ul>
```

For clickable links use `list-group-item-action` with actual links. List groups themselves need only CSS unless combined with interactive plugins.

## 5. Tooltips and popovers

A tooltip provides a brief hint on hover or keyboard focus. A popover provides more detailed information, normally on click. Both require explicit initialisation, unlike the basic accordion, tabs and dropdown.

``` html
<button type="button" class="btn btn-outline-danger" data-bs-toggle="tooltip"
  data-bs-title="Removes this trainee permanently">Delete</button>
<button type="button" class="btn btn-outline-primary" data-bs-toggle="popover"
  data-bs-title="Score range" data-bs-content="Enter an integer from 0 to 100.">Score help</button>
```

In `app.js`:

``` javascript
document.querySelectorAll('[data-bs-toggle="tooltip"]')
  .forEach(el => new bootstrap.Tooltip(el));
document.querySelectorAll('[data-bs-toggle="popover"]')
  .forEach(el => new bootstrap.Popover(el));
```

-   `document` represents the webpage DOM (Document Object Model).
-   `querySelectorAll()` finds all matching elements.
-   `forEach()` runs a function for every matched element.
-   `el =>` is an arrow function receiving one element.
-   `new bootstrap.Tooltip(el)` creates the tooltip instance.

Remove the initialisation script and reload to verify that the Bootstrap tooltip no longer appears; restore it and test again. Do not rely on tooltips for essential information or inaccessible hover-only controls.

## 6. Bootstrap JavaScript: data attributes and JS API

`data-bs-toggle` identifies the behaviour; `data-bs-target` identifies the element to control; `data-bs-dismiss` closes a component. Bootstrap reads these attributes and handles events for supported components.

``` html
<button type="button" data-bs-toggle="modal" data-bs-target="#deleteModal">Delete</button>
```

A simplified conceptual equivalent (not Bootstrap's actual implementation):

``` javascript
// Alternative to data-attribute activation; do not install both handlers.
button.addEventListener('click', () => {
  const target = document.querySelector('#deleteModal');
  bootstrap.Modal.getOrCreateInstance(target).show();
});
```

Programmatic control of an existing modal:

``` javascript
const modalEl = document.getElementById('deleteModal');
const modal = bootstrap.Modal.getOrCreateInstance(modalEl);
// Call these separately when needed:
// modal.show();
// modal.hide();
modalEl.addEventListener('show.bs.modal', event => {
  console.log('Modal is about to open');
});
```

  Event               When it fires
  ------------------- ------------------------------
  `show.bs.modal`     Opening begins
  `shown.bs.modal`    Opening transition completes
  `hide.bs.modal`     Closing begins
  `hidden.bs.modal`   Closing transition completes

These events allow application code to prepare content or respond to user interactions. Week 8 introduces DOM manipulation and `fetch()` for real API calls.

## 7. Offcanvas

An offcanvas is a panel that slides in from a screen edge, useful for mobile navigation or filters.

``` html
<button class="btn btn-primary d-lg-none" type="button" data-bs-toggle="offcanvas"
  data-bs-target="#mobileNav" aria-controls="mobileNav">Menu</button>
<div class="offcanvas offcanvas-start" tabindex="-1" id="mobileNav" aria-labelledby="mobileNavLabel">
  <div class="offcanvas-header">
    <h5 id="mobileNavLabel">Trainee Portal</h5>
    <button type="button" class="btn-close" data-bs-dismiss="offcanvas" aria-label="Close"></button>
  </div>
  <div class="offcanvas-body">
    <a href="index.html" class="d-block mb-2">Home</a>
    <a href="trainees.html" class="d-block mb-2">Trainees</a>
    <a href="trainee-create.html" class="d-block">Create trainee</a>
  </div>
</div>
```

`offcanvas-start`, `offcanvas-end`, `offcanvas-top` and `offcanvas-bottom` determine the edge. `d-lg-none` hides the trigger at 992px and above.

  ----------------------------------------------------------------------------
  Collapsing navbar                    Offcanvas
  ------------------------------------ ---------------------------------------
  Expands navigation within the page   Slides a separate panel over the page

  Suitable for a few links             Suitable for larger menus or filters

  Simple, compact layout               More room for navigation content
  ----------------------------------------------------------------------------

## 8. Carousel

A carousel cycles through images or content slides. Controls move between slides and indicators select a slide directly.

``` html
<div id="trainingCarousel" class="carousel slide">
  <div class="carousel-indicators">
    <button type="button" data-bs-target="#trainingCarousel" data-bs-slide-to="0" class="active" aria-current="true" aria-label="Slide 1"></button>
    <button type="button" data-bs-target="#trainingCarousel" data-bs-slide-to="1" aria-label="Slide 2"></button>
  </div>
  <div class="carousel-inner">
    <div class="carousel-item active"><img src="slide1.jpg" class="d-block w-100" alt="Training classroom"></div>
    <div class="carousel-item"><img src="slide2.jpg" class="d-block w-100" alt="Team project session"></div>
  </div>
  <button type="button" class="carousel-control-prev" data-bs-target="#trainingCarousel" data-bs-slide="prev">
    <span class="carousel-control-prev-icon" aria-hidden="true"></span><span class="visually-hidden">Previous</span>
  </button>
  <button type="button" class="carousel-control-next" data-bs-target="#trainingCarousel" data-bs-slide="next">
    <span class="carousel-control-next-icon" aria-hidden="true"></span><span class="visually-hidden">Next</span>
  </button>
</div>
```

Supply your own image files. `carousel-inner` contains slides; `carousel-item active` sets the initial slide; `data-bs-slide` specifies direction. `data-bs-ride="carousel"` enables automatic cycling; manual cycling is preferable when automatic motion is unnecessary.

## 9. Customising Bootstrap

CSS custom properties (design tokens) store reusable design values. Define project colours and fonts in one place and load custom CSS after Bootstrap.

**Important correction to the PDF:** In compiled Bootstrap 5.3, changing `--bs-primary` alone does not recolour every primary button, badge or utility. Some utilities read `--bs-primary-rgb`; buttons use component-specific variables. Use the relevant tokens together or compile Bootstrap from Sass with a custom `$primary` value.

``` css
:root {
  --bs-primary: #0f6e56;
  --bs-primary-rgb: 15, 110, 86;
  --bs-font-sans-serif: 'Segoe UI', Arial, sans-serif;
  --bs-body-font-family: var(--bs-font-sans-serif);
  --bs-link-color: var(--bs-primary);
  --bs-link-color-rgb: var(--bs-primary-rgb);
  --bs-link-hover-color: #0b5140;
  --bs-link-hover-color-rgb: 11, 81, 64;
}
.btn-primary {
  --bs-btn-color: #fff;
  --bs-btn-bg: var(--bs-primary);
  --bs-btn-border-color: var(--bs-primary);
  --bs-btn-hover-color: #fff;
  --bs-btn-hover-bg: #0c5c48;
  --bs-btn-hover-border-color: #0c5c48;
  --bs-btn-active-color: #fff;
  --bs-btn-active-bg: #0b5140;
  --bs-btn-active-border-color: #0b5140;
  --bs-btn-focus-shadow-rgb: 15, 110, 86;
  --bs-btn-disabled-bg: var(--bs-primary);
  --bs-btn-disabled-border-color: var(--bs-primary);
}
.btn-outline-primary {
  --bs-btn-color: var(--bs-primary);
  --bs-btn-border-color: var(--bs-primary);
  --bs-btn-hover-color: #fff;
  --bs-btn-hover-bg: var(--bs-primary);
  --bs-btn-hover-border-color: var(--bs-primary);
  --bs-btn-active-color: #fff;
  --bs-btn-active-bg: var(--bs-primary);
  --bs-btn-active-border-color: var(--bs-primary);
  --bs-btn-disabled-color: var(--bs-primary);
  --bs-btn-disabled-border-color: var(--bs-primary);
  --bs-btn-focus-shadow-rgb: 15, 110, 86;
}
```

This covers common primary utilities and buttons; other components (such as pagination or active list items) may need their own variables. Inspect computed styles and verify all states, including contrast and keyboard focus. Avoid unnecessary `!important` rules. Use plain custom CSS when no Bootstrap utility fits a specific layout or animation.

### Bootstrap Icons

``` html
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.css">
<button type="button" class="btn btn-outline-danger"><i class="bi bi-trash" aria-hidden="true"></i> Delete</button>
<button type="button" class="btn btn-outline-primary"><i class="bi bi-pencil" aria-hidden="true"></i> Edit</button>
<button type="button" class="btn btn-primary"><i class="bi bi-plus-circle" aria-hidden="true"></i> Add</button>
```

Icons are a separate library. Provide accessible labels for icon-only buttons.
