# S3-T07 – Accessibility & HTML Review

## 1. What is Web Accessibility?

Web accessibility means designing websites so that everyone, including people with disabilities, can use them.

## 2. Important Accessibility Practices

- Add `alt` text to images to describe them.
- Use headings in the correct order, such as `<h1>`, `<h2>`, and `<h3>`.
- Use `<label>` for form input fields.
- Make links clear and meaningful.
- Use good text and background colour contrast.
- Make sure the website can be used with a keyboard.
- Use semantic HTML elements such as `<header>`, `<nav>`, `<main>`, and `<footer>`.

## 3. HTML Accessibility Example

```html
<h1>Student Portal</h1>

<img src="student.jpg" alt="Student reading a book">

<form>
    <label for="email">Email:</label>
    <input type="email" id="email" name="email" required>
    <button type="submit">Submit</button>
</form>
```

The image has alternative text and the input has a matching label.

## 4. What is HTML Review?

HTML review means checking HTML code to make sure it is correct, readable, and accessible.

### Review Checklist

1. Check that the page has `<!DOCTYPE html>`.
2. Check that the page has `html`, `head`, and `body` elements.
3. Check that elements are properly closed where required.
4. Check that images have suitable `alt` text.
5. Check that form fields have labels.
6. Check that headings are in a logical order.
7. Check that semantic elements are used correctly.
8. Check the page using the W3C HTML Validator.

## 5. Useful HTML Attributes

| Attribute | Purpose |
|---|---|
| `alt` | Gives alternative text for an image. |
| `for` | Connects a label to an input using its `id`. |
| `id` | Gives an element a unique identifier. |
| `required` | Makes a form field compulsory. |
| `aria-label` | Provides an accessible name when needed. |
| `lang` | Defines the language of the page. |

## 6. Personal Notes

- Accessibility helps everyone use a website.
- Images should have meaningful `alt` text.
- Form inputs should have labels.
- Headings should follow a logical order.
- Semantic HTML makes page structure easier to understand.
- The HTML Validator helps identify HTML errors.

## 7. Hands-on Practice

1. Open an existing HTML page.
2. Check that all images have suitable `alt` text.
3. Check that every form input has a label.
4. Check heading order and semantic elements.
5. Fix any errors reported by the validator.

