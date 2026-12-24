# HTML5 Document Structure & Semantic Elements

## Objective
Understand the basic structure of an HTML5 document and learn how to use semantic HTML elements to organize webpage content.

## 1. HTML5 Document Structure

HTML5 is used to create and structure web pages.

Every HTML5 document follows a standard structure:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Portal</title>
</head>
<body>

    <h1>Welcome to Student Portal</h1>
    <p>This is my first HTML5 webpage.</p>

</body>
</html>
```

### Explanation of HTML Tags

| Tag | Purpose |
|---|---|
| `<!DOCTYPE html>` | Declares the HTML5 document. |
| `<html>` | Root element of the webpage. |
| `<head>` | Contains metadata and page information. |
| `<meta>` | Provides information about the webpage. |
| `<title>` | Defines the browser tab title. |
| `<body>` | Contains visible webpage content. |

## 2. Semantic Elements in HTML5

Semantic elements are HTML tags that clearly describe the purpose of their content.

### Important Semantic Elements

| Element | Purpose |
|---|---|
| `<header>` | Defines the introductory section of a webpage. |
| `<nav>` | Defines navigation links. |
| `<main>` | Contains the main content of the webpage. |
| `<section>` | Groups related content. |
| `<article>` | Defines independent content such as blog posts. |
| `<aside>` | Defines additional or sidebar content. |
| `<footer>` | Defines the bottom section of a webpage. |

## 3. Semantic vs Non-Semantic Elements

**Semantic elements:**
- `<header>`
- `<nav>`
- `<main>`
- `<section>`
- `<article>`
- `<footer>`

**Non-semantic elements:**
- `<div>`
- `<span>`

Semantic elements describe their purpose, whereas non-semantic elements do not describe their purpose by themselves.

## 4. Practical Implementation

Create a file named `index.html` and implement a Student Portal webpage using HTML5 semantic elements.

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Portal</title>
</head>
<body>

    <header>
        <h1>Student Portal</h1>
        <p>Welcome to our learning platform</p>
    </header>

    <nav>
        <a href="#home">Home</a>
        <a href="#courses">Courses</a>
        <a href="#about">About</a>
        <a href="#contact">Contact</a>
    </nav>

    <main>
        <section id="home">
            <h2>Home</h2>
            <p>Welcome to the Student Portal.</p>
        </section>

        <section id="courses">
            <h2>Our Courses</h2>

            <article>
                <h3>HTML5</h3>
                <p>Learn HTML fundamentals.</p>
            </article>

            <article>
                <h3>CSS3</h3>
                <p>Learn website styling.</p>
            </article>
        </section>

        <aside>
            <h3>Announcements</h3>
            <p>New batch registration is open!</p>
        </aside>
    </main>

    <footer>
        <p>&copy; 2026 Student Portal. All rights reserved.</p>
    </footer>

</body>
</html>
```

## 5. Benefits of Semantic Elements

1. Improves code readability.
2. Makes webpage structure easier to understand.
3. Helps search engines understand webpage content.
4. Improves accessibility for screen readers.
5. Makes code easier to maintain.

## 6. Learning Outcomes

After completing this topic, trainees should be able to:

- Understand the basic HTML5 document structure.
- Identify the purpose of HTML5 tags.
- Differentiate semantic and non-semantic elements.
- Use semantic elements to structure a webpage.
- Create a basic Student Portal webpage using HTML5.

## Conclusion

HTML5 provides the foundation for creating web pages. Semantic elements help organize webpage content into meaningful sections, making websites more readable, accessible, and maintainable.