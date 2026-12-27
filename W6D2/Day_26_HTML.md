# Day 26 – HTML5: Forms, Accessibility and Lab

## 1. Forms and input types
- `<form action="..." method="...">` specifies the submission destination and HTTP method.
- GET sends values in the query string and is suitable for retrieval; POST sends data in the request body and is suitable for changes.
- Input types include text, email, password, number, date, tel, URL and search. `<textarea>` accepts multiline text.
- `name` identifies submitted fields; `id` associates fields with labels; `value` sets an initial value.

## 2. Choice controls
- Checkboxes allow independent selections; radio buttons with the same name form a mutually exclusive group.
- `<select>` and `<option>` create dropdowns; `<optgroup>` groups options.
- `<datalist>` offers suggestions without restricting input to those suggestions.
- `checked` and `selected` prefill choice controls.

## 3. Validation and labels
- `required`, `minlength`, `maxlength`, `min`, `max`, `step` and `pattern` provide browser validation.
- `<label for="...">` must match the input ID; `<fieldset>` and `<legend>` group related controls.
- Server-side validation remains necessary because browser validation can be bypassed.

```html
<form action="/trainees" method="post">
  <fieldset>
    <legend>Trainee details</legend>
    <label for="name">Name</label>
    <input id="name" name="name" required minlength="2" maxlength="80">
    <label for="email">Email</label>
    <input id="email" name="email" type="email" required>
    <label for="score">Score</label>
    <input id="score" name="score" type="number" min="0" max="100" step="1">
  </fieldset>
  <button type="submit">Save</button>
  <button type="button">Cancel</button>
</form>
```

## 4. Buttons and form usability
- `submit` submits, `reset` restores initial values, and `button` has no default submission action.
- Specify button types explicitly to avoid accidental submission.
- `placeholder` is a hint, not a replacement for a label; `autocomplete` helps users fill fields.
- `readonly` fields are generally submitted; disabled fields are not.

## 5. Accessibility
- WCAG follows POUR: Perceivable, Operable, Understandable and Robust.
- Prefer native semantic HTML before ARIA. `aria-label` names otherwise unnamed controls; `aria-current="page"` identifies the active navigation link.
- Test keyboard navigation with Tab and Shift+Tab; preserve visible focus and avoid positive tabindex values.
- WCAG AA text contrast: at least 4.5:1 for normal text and 3:1 for large text.

## 6. Skip links and lab
```html
<a href="#main-content">Skip to main content</a>
<header><nav><a href="index.html">Home</a></nav></header>
<main id="main-content"><h1>Trainee Portal</h1></main>
<footer>Student portal</footer>
```
- Make the skip link the first focusable element.
- Build a shared base layout, trainee list, detail view using `article` and `dl`, create form and prefilled edit form.
- Connect all pages with relative navigation and mark the current page.
