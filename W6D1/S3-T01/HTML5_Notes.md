# S3-T01 – HTML5 Document Structure & Semantic Elements

## 1. What is HTML5?

HTML5 is used to create the structure of web pages. It defines elements like headings, paragraphs, images, links, and forms.

## 2. Basic HTML5 Structure

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>My First Page</title>
</head>
<body>
    <h1>Welcome</h1>
    <p>This is my first webpage.</p>
</body>
</html>
```

- `<!DOCTYPE html>` – Declares an HTML document.
- `<html>` – Root element of the page.
- `<head>` – Contains page information.
- `<title>` – Sets the browser tab title.
- `<body>` – Contains visible webpage content.

## 3. Semantic Elements

Semantic elements clearly describe the purpose of webpage content.

| Element | Purpose |
|---|---|
| `<header>` | Top or introductory content |
| `<nav>` | Navigation links |
| `<main>` | Main page content |
| `<section>` | Groups related content |
| `<article>` | Independent content |
| `<aside>` | Related side content |
| `<footer>` | Bottom or footer content |

## 4. Semantic vs Non-Semantic Elements

- **Semantic:** `<header>`, `<nav>`, `<main>`, `<footer>` – describe the content's purpose.
- **Non-semantic:** `<div>`, `<span>` – general-purpose containers.

## 5. Benefits of Semantic HTML

1. Makes code easy to understand.
2. Improves webpage structure.
3. Supports accessibility.
4. Makes code easier to maintain.

## 6. Personal Notes

- HTML5 is used to structure web pages.
- The `<head>` contains page information.
- The `<body>` contains visible content.
- Semantic elements explain the meaning of each page section.
- `<div>` and `<span>` are non-semantic elements.

## 7. Hands-on Practice

Create an `index.html` file and add:

- A heading inside `<header>`.
- Navigation links inside `<nav>`.
- Main content inside `<main>`.
- Related content inside `<section>`.
- A copyright message inside `<footer>`.
