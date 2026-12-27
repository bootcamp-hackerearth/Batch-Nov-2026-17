# S3-T08 — Accessibility & HTML Review Report

## 1. Scope

This review covers the two pages supplied from the previous hands-on tasks:

| **Source task** | **Page reviewed** | **Main content** |
|---|---|---|
| W6D1 — S3-T02 | `S3-T02/index.html` | Student portal, navigation, about section, courses and footer |
| W6D2 — S3-T05 | `S3-T05/index.html` | Student registration form and grouped student-results table |

## 2. Before Review — Findings from Source Inspection

The original pages already contained semantic HTML. The Student Portal included descriptive image `alt` text. The registration page included labels, native form validation, a table caption and grouped table headers.

The following improvements were identified:

| **Area** | **Before review** | **Improvement required** |
|---|---|---|
| Keyboard navigation | No skip link was provided. | Add a skip link to bypass repeated navigation. |
| Focus visibility | No custom focus indicator was defined. | Add a clear `:focus-visible` outline. |
| Main landmark | Main content existed but did not have a skip-link target. | Add a stable `main-content` target. |
| Form grouping | Registration fields were not grouped with a fieldset and legend. | Group related fields using `<fieldset>` and `<legend>`. |
| Table accessibility | Table already had a caption and grouped column headers. | Add row-header semantics for student names. |
| Small screens | The results table could be difficult to view on a narrow screen. | Add a horizontal overflow wrapper. |

## 3. Fixes Implemented

### Student Portal — S3-T02

- Added a **Skip to main content** link.
- Added `id="main-content"` to the main content area.
- Added explicit text, background and link colours.
- Added a visible focus outline for keyboard navigation.
- Added responsive image sizing.
- Preserved semantic elements and descriptive image `alt` text.

### Student Registration and Results — S3-T05

- Added a **Skip to main content** link.
- Added `id="main-content"` to the main content area.
- Added visible focus styles for links and form controls.
- Grouped registration fields using `<fieldset>` and `<legend>`.
- Preserved labels and native validation attributes.
- Added row-header semantics to student names.
- Added a responsive wrapper around the results table.

## 4. Colour Contrast Review

The updated pages use dark text on light backgrounds and a clearly visible focus outline. The following combinations are from the updated CSS:

| **Usage** | **Foreground** | **Background** | **Approx. ratio** | **WCAG AA target** | **Result** |
|---|---|---|---:|---:|---|
| S3-T02 body text | `#202124` | `#FFFFFF` | 16.10:1 | 4.5:1 | Pass |
| S3-T02 link text | `#0645AD` | `#FFFFFF` | 8.53:1 | 4.5:1 | Pass |
| S3-T02 focus outline | `#B54708` | `#FFFFFF` | 5.02:1 | 3:1 non-text reference | Pass |
| S3-T05 body text | `#222222` | `#F5F7FA` | 14.82:1 | 4.5:1 | Pass |
| S3-T05 table text | `#222222` | `#E8EEF5` | 13.62:1 | 4.5:1 | Pass |

These are calculated colour-pair estimates, not a browser contrast-checker report. Recheck the final rendered pages if other styles override these colours.

## 5. Keyboard Review Checklist

The following items were checked from the updated source code. Manual browser testing is still required.

| **Check** | **Source-level status** | **Manual browser evidence** |
|---|---|---|
| Skip link is available before main content | Implemented | Pending keyboard test |
| Main content has a skip-link target | Implemented | Pending keyboard test |
| Links and form controls use native elements | Verified by source inspection | Pending keyboard test |
| Focus indicator is defined | Implemented in CSS | Pending visual browser test |
| No positive `tabindex` values added | Verified by source inspection | Pending keyboard test |
| Form labels are associated with inputs | Verified by source inspection | Pending browser test |
| Images have descriptive alt text | Verified in S3-T02 source | Pending browser check |
| Table caption and grouped headers are present | Verified in S3-T05 source | Pending browser check |

## 6. Lighthouse Before-and-After Audit

**Audit status: Not run in this environment.** No Lighthouse score or issue count is fabricated.

Run the audit locally for both updated pages:

1. Open `S3-T02/index.html` in Google Chrome.
2. Open Developer Tools using `F12`.
3. Select the **Lighthouse** tab.
4. Select the **Accessibility** category and run the audit.
5. Record the score and save a screenshot.
6. Repeat the same steps for `S3-T05/index.html`.
7. Enter the actual scores and findings below.

| **Page** | **Before score** | **After score** | **Before critical issues** | **After critical issues** |
|---|---|---|---|---|
| Student Portal | Not recorded | Not recorded | Not recorded | Not recorded |
| Registration and Results | Not recorded | Not recorded | Not recorded | Not recorded |

## 7. Conclusion

Source-level accessibility improvements have been made to the Student Portal and Student Registration and Results pages. The changes add skip navigation, visible keyboard focus, improved form grouping and clearer table semantics while preserving the original HTML content.
