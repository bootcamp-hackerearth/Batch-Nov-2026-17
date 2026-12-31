# Day 32 -- Bootstrap 5: The Component Library

Sprint 3 · Week 7 · Bootstrap Day 2

## Learning objectives

Build responsive navigation, buttons, cards, forms, feedback components, tables and confirmation dialogs using Bootstrap 5 while preserving HTML accessibility.

## 1. Navigation

-   `navbar`: navigation container.
-   `navbar-expand-lg`: expanded at 992px and above; collapses below 992px.
-   `navbar-brand`: site name or logo.
-   `navbar-toggler`: hamburger button.
-   `collapse navbar-collapse`: collapsible menu.
-   `nav-link active`: visually identifies the current page; `aria-current="page"` communicates it to assistive technology.
-   `ms-auto`: pushes links to the end of the navigation row.

``` html
<nav class="navbar navbar-expand-lg navbar-dark bg-primary">
  <div class="container-fluid">
    <a class="navbar-brand" href="/">Trainee Portal</a>
    <button type="button" class="navbar-toggler" data-bs-toggle="collapse"
      data-bs-target="#navMenu" aria-controls="navMenu" aria-expanded="false" aria-label="Toggle navigation">
      <span class="navbar-toggler-icon"></span>
    </button>
    <div class="collapse navbar-collapse" id="navMenu">
      <ul class="navbar-nav ms-auto">
        <li class="nav-item"><a class="nav-link active" href="/" aria-current="page">Home</a></li>
        <li class="nav-item"><a class="nav-link" href="/trainees">Trainees</a></li>
      </ul>
    </div>
  </div>
</nav>
```

Breadcrumbs show the page hierarchy using `breadcrumb` and `breadcrumb-item`. Pagination provides page navigation using `pagination`, `page-item` and `page-link`. Both navigation regions need descriptive `aria-label` attributes.

``` html
<nav aria-label="breadcrumb">
  <ol class="breadcrumb">
    <li class="breadcrumb-item"><a href="/">Home</a></li>
    <li class="breadcrumb-item"><a href="/trainees">Trainees</a></li>
    <li class="breadcrumb-item active" aria-current="page">Alice</li>
  </ol>
</nav>
<nav aria-label="Trainee pages">
  <ul class="pagination">
    <li class="page-item active"><a class="page-link" href="?page=1" aria-current="page">1</a></li>
    <li class="page-item"><a class="page-link" href="?page=2">2</a></li>
  </ul>
</nav>
```

## 2. Buttons

  Class or attribute        Purpose
  ------------------------- ------------------------------------
  `btn btn-primary`         Primary action
  `btn-success`             Successful or positive action
  `btn-danger`              Destructive action
  `btn-outline-secondary`   Secondary outlined action
  `btn-sm`, `btn-lg`        Small and large sizes
  `disabled`                Prevents interaction with a button
  `btn-group`               Groups related actions

``` html
<div class="btn-group" role="group" aria-label="Trainee actions">
  <a href="/trainees/1" class="btn btn-outline-primary">View</a>
  <a href="/trainees/1/edit" class="btn btn-outline-secondary">Edit</a>
  <button type="button" class="btn btn-outline-danger">Delete</button>
</div>
```

Use `type="submit"` to submit forms and `type="button"` for Cancel or modal triggers. Bootstrap styling does not change native button behaviour. Use the actual disabled attribute, not merely a CSS class.

## 3. Cards

Cards display self-contained information. `card-header`, `card-body` and `card-footer` structure the content. `card-title`, `card-subtitle`, `card-text`, `card-link` and `card-img-top` style individual parts.

``` html
<div class="row row-cols-1 row-cols-md-3 g-3">
  <div class="col">
    <article class="card h-100">
      <div class="card-body">
        <h5 class="card-title">Alice</h5>
        <h6 class="card-subtitle mb-2 text-muted">Sprint 1</h6>
        <p class="card-text">Score: 92</p>
        <a class="card-link" href="/trainees/1">View details</a>
      </div>
    </article>
  </div>
  <!-- Repeat columns for other trainees. -->
</div>
```

`row-cols-1` gives one card per row below 768px; `row-cols-md-3` gives three from 768px onwards. `g-3` adds gutters. Horizontal cards use `row g-0`, `col-md-4` for an image and `col-md-8` for content, with `img-fluid` for responsive images.

## 4. Forms and validation

  -------------------------------------------------------------------------------------------
  Class                                                  Purpose
  ------------------------------------------------------ ------------------------------------
  `form-control`                                         Text inputs and textareas

  `form-label`                                           Labels

  `form-select`                                          Dropdowns

  `form-check`, `form-check-input`, `form-check-label`   Checkboxes and radio buttons

  `form-floating`                                        Floating labels

  `form-range`                                           Range sliders

  `is-valid`, `is-invalid`                               Visual validation states

  `valid-feedback`, `invalid-feedback`                   Validation messages

  `input-group`, `input-group-text`                      Attached symbols, units or buttons
  -------------------------------------------------------------------------------------------

``` html
<form>
  <div class="mb-3">
    <label for="name" class="form-label">Name</label>
    <input id="name" name="name" class="form-control" required>
  </div>
  <div class="mb-3">
    <label for="score" class="form-label">Score</label>
    <input id="score" name="score" type="number" min="0" max="100" required
      class="form-control is-invalid" value="150" aria-describedby="scoreError" aria-invalid="true">
    <div id="scoreError" class="invalid-feedback">Score must be between 0 and 100.</div>
  </div>
  <button type="submit" class="btn btn-primary">Create Trainee</button>
  <button type="button" class="btn btn-outline-secondary">Cancel</button>
</form>
```

Validation-state classes display results; they do not validate data automatically. Preserve matching label `for` and input `id`, required attributes, and fieldset/legend for grouped fields. Server-side validation remains necessary.

``` html
<div class="form-floating mb-3">
  <input type="email" class="form-control" id="email" placeholder="name@example.com">
  <label for="email">Email address</label>
</div>
<label for="username" class="form-label">Username</label>
<div class="input-group">
  <span class="input-group-text">@</span>
  <input id="username" class="form-control">
</div>
```

## 5. Alerts, badges, progress bars and spinners

Alerts display API success/error messages. Contextual variants include `alert-success`, `alert-danger`, `alert-warning` and `alert-info`. `role="alert"` helps announce feedback to assistive technology.

``` html
<div class="alert alert-success alert-dismissible fade show" role="alert">
  Trainee created successfully.
  <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
</div>
<span class="badge bg-success">Active</span>
<span class="badge bg-secondary">Paused</span>
<div class="progress" role="progressbar" aria-label="Sprint progress"
  aria-valuenow="75" aria-valuemin="0" aria-valuemax="100">
  <div class="progress-bar" style="width:75%">75%</div>
</div>
<button type="submit" class="btn btn-primary" disabled>
  <span class="spinner-border spinner-border-sm" aria-hidden="true"></span>
  Saving...
</button>
```

Badges display counts or statuses. Progress bars display completion; update both width and ARIA value when progress changes. `spinner-border` and `spinner-grow` indicate loading. Disable the triggering button while a request is pending to prevent repeated submissions.

## 6. Tables and modals

`table` provides basic styling, `table-striped` alternates row backgrounds, `table-hover` highlights hovered rows, and `table-bordered` adds borders. Wrap the table in `table-responsive` for horizontal scrolling on small screens. Preserve caption, thead, tbody and th scope attributes.

``` html
<div class="table-responsive">
  <table class="table table-striped table-hover">
    <caption>Sprint 1 trainees</caption>
    <thead><tr><th scope="col">Name</th><th scope="col">Score</th><th scope="col">Actions</th></tr></thead>
    <tbody><tr><td>Alice</td><td>92</td><td>
      <button type="button" class="btn btn-outline-danger" data-bs-toggle="modal" data-bs-target="#deleteModal">Delete</button>
    </td></tr></tbody>
  </table>
</div>
<div class="modal fade" id="deleteModal" tabindex="-1" aria-labelledby="deleteTitle" aria-hidden="true">
  <div class="modal-dialog">
    <div class="modal-content">
      <div class="modal-header"><h5 class="modal-title" id="deleteTitle">Confirm Delete</h5></div>
      <div class="modal-body">Delete Alice? This cannot be undone.</div>
      <div class="modal-footer">
        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
        <button type="button" class="btn btn-danger" id="confirmDeleteBtn">Confirm Delete</button>
      </div>
    </div>
  </div>
</div>
```

The initial Delete button only opens the modal. Cancel closes it without sending a request. Only the dedicated Confirm button should trigger the DELETE API request. Actual API wiring is Week 8 material. A modal prevents accidental clicks, not unauthorized requests; server-side checks remain necessary.

## 7. Bootstrap CSS versus JavaScript

CSS handles styling of buttons, cards, forms, tables, badges, progress bars and spinners. Bootstrap JavaScript is required for collapsing navbars, dismissible alerts and modals. The `data-bs-toggle`, `data-bs-target` and `data-bs-dismiss` attributes configure these behaviours.


