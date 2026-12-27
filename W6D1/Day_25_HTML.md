# Day 25 – HTML5: Links, Images, Media and Tables

## 1. Links
- The anchor element `<a>` uses `href` to specify a destination.
- Relative URLs (`about.html`, `../index.html`) link within a project; absolute URLs include the full address.
- Fragment links (`#details`) jump to an element with the matching ID.
- `mailto:` opens an email client; `tel:` opens a calling application.
- Use descriptive link text and `rel="noopener noreferrer"` with `target="_blank"` for external links.

```html
<a href="trainees.html">View trainees</a>
<a href="#details">Jump to details</a>
<a href="https://example.com" target="_blank" rel="noopener noreferrer">External resource</a>
```

## 2. Images
- `<img>` uses `src`, `alt`, `width` and `height`.
- Meaningful images need descriptive alternative text; decorative images use `alt=""`.
- Dimensions help reserve layout space; `loading="lazy"` delays off-screen image loading.
- `<figure>` and `<figcaption>` associate an image with its caption.

```html
<figure>
  <img src="demo.jpg" alt="Trainee presenting a project" width="400" height="300" loading="lazy">
  <figcaption>Project review session.</figcaption>
</figure>
```

## 3. Responsive images
- `srcset` supplies alternative image resolutions; `sizes` describes the intended display width.
- `<picture>` and `<source media="...">` allow different image compositions for different screens.
- Keep an `<img>` fallback with appropriate alt text.

## 4. Audio and video
- `<audio>` and `<video>` embed media without plugins.
- `controls` enables playback controls; `poster` provides a video preview.
- Multiple `<source>` elements provide alternative formats. `<track>` adds captions using WebVTT.

```html
<video controls poster="preview.jpg">
  <source src="demo.mp4" type="video/mp4">
  <track kind="captions" src="captions.vtt" srclang="en" label="English">
  Your browser does not support video.
</video>
```

## 5. Tables
- `<table>` contains `<thead>`, `<tbody>` and optionally `<tfoot>`.
- `<tr>` defines a row, `<th>` a header and `<td>` a data cell.
- `colspan` and `rowspan` merge cells across columns and rows.

## 6. Accessible tables
- `<caption>` names the table; `scope="col"` and `scope="row"` identify header relationships.
- Use tables for tabular data, not page layout.

```html
<table>
  <caption>Student marks</caption>
  <thead><tr><th scope="col">Name</th><th scope="col">Score</th></tr></thead>
  <tbody><tr><th scope="row">Anu</th><td>85</td></tr></tbody>
</table>
```

## Practical learning
Connected portal pages using relative links, added accessible images and media, and built a structured gradebook table.
