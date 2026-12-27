# S3-T08 — Accessibility & HTML Review Report

## Sprint 3 — Day 2 (W6D3)

## 1. Scope

This review covers the two pages created in the previous hands-on tasks:

| Source task | Page reviewed | Main content |
|---|---|---|
| W6D1 — S3-T02 | `student-portal/index.html` | Navigation, home, courses, profile and contact |
| W6D2 — S3-T05 | `index.html` | Registration form and grouped student-results table |

## 2. Before Review — Findings from Source Inspection

The original pages already used semantic HTML, meaningful headings, descriptive image alternatives, form labels and table header associations. The following improvements were identified from source inspection:

| Area | Before review | Improvement required |
|---|---|---|
| Keyboard navigation | Native links, inputs and button were keyboard-operable; no skip link was provided. | Add a visible-on-focus skip link to bypass repeated content. |
| Focus visibility | No project-defined focus indicator existed. | Add a high-visibility `:focus-visible` outline. |
| Colour contrast | The pages had no authored colour palette to verify consistently. | Define explicit text, link, button and background colours and check their contrast. |
| Main landmark | A `<main>` landmark existed, but there was no direct skip-navigation target. | Add a stable main-content target. |
| Form feedback | Native required/pattern constraints existed; phone pattern had no explanatory title. | Add a concise phone-format instruction through the native `title` attribute. |
| Table structure | Caption, grouped headers, row headers and footer were already present. | Preserve the existing semantic table structure. |

## 3. Fixes Implemented

### Student Portal — S3-T02

- Added a skip link labelled **Skip to main content**.
- Added `id="main-content"` and `tabindex="-1"` to the main landmark as the skip target.
- Added a stylesheet with explicit text, background and link colours.
- Added a visible keyboard focus outline for links and focusable controls.
- Preserved the semantic navigation, headings, sections, articles and image alt text.
- Added image width and height attributes to reserve layout space.

### Student Registration and Results — S3-T05

- Added a skip link and a focusable main-content target.
- Added visible focus styles for form controls and the submit button.
- Added clear form-field spacing and explicit foreground/background colours.
- Added a phone input hint through `title="Enter exactly 10 digits."`.
- Added `inputmode="numeric"` for the phone field.
- Added a responsive overflow wrapper around the table.
- Preserved labels, native validation, caption, grouped headers, row headers and totals footer.

## 4. Colour Contrast Review

The following ratios are calculated from the CSS colour values added in this task. Ratios are theoretical sRGB contrast calculations, not a browser plugin report.

| Usage | Foreground | Background | Approx. ratio | WCAG AA target | Result |
|---|---|---|---:|---:|---|
| Body text | `#1F2937` | `#FFFFFF` | 14.68:1 | 4.5:1 | Pass |
| Link text | `#0645AD` | `#FFFFFF` | 8.53:1 | 4.5:1 | Pass |
| Button text | `#FFFFFF` | `#174EA6` | 7.85:1 | 4.5:1 | Pass |
| Focus outline | `#005FCC` | `#FFFFFF` | 5.98:1 | 3:1 non-text indicator reference | Pass |
| Table border | `#6B7280` | `#FFFFFF` | 4.83:1 | 3:1 non-text reference | Pass |

The ratios above apply to the specified foreground/background pairs. Check the final rendered page if additional styles or browser extensions override these values.

## 5. Keyboard Review Checklist

The following items are implementation checks based on the updated source. Perform the manual browser checks and record the actual outcome before submission.

| Check | Source-level status | Manual browser evidence |
|---|---|---|
| Skip link is first in document order | Implemented | Pending keyboard test |
| Links and form controls use native interactive elements | Verified by source inspection | Pending keyboard test |
| Focus indicator is defined | Implemented in CSS | Pending visual browser test |
| Main content is the skip-link target | Implemented | Pending keyboard test |
| No positive `tabindex` values added | Verified by source inspection | Pending keyboard test |
| Form labels are associated with inputs | Verified by source inspection | Pending browser test |
| Meaningful images have alt text | Verified by source inspection | Pending screen-reader/browser check |
| Table has caption and header associations | Verified by source inspection | Pending assistive-technology check |

## 6. Lighthouse Before-and-After Audit

**Audit status: Not run in this environment.** No Lighthouse score or issue count is fabricated.

Run the audit locally for both pages:

1. Open the page in Google Chrome.
2. Open Developer Tools (`F12`).
3. Select the **Lighthouse** tab.
4. Select the **Accessibility** category.
5. Generate and save the report for the original version if available.
6. Generate and save the report for the updated version.
7. Record the actual scores and findings below.

| Page | Before score | After score | Before critical issues | After critical issues |
|---|---:|---:|---:|---:|
| Student Portal | Not recorded | Not recorded | Not recorded | Not recorded |
| Registration and Results | Not recorded | Not recorded | Not recorded | Not recorded |

## 7. Final Verification Still Required

- [ ] Open both updated pages in a browser.
- [ ] Press `Tab` from the top and verify the skip link appears.
- [ ] Press `Enter` on the skip link and confirm focus moves to main content.
- [ ] Use `Tab` and `Shift + Tab` through every link, input and button.
- [ ] Confirm every focused element has a visible outline.
- [ ] Submit the form with empty and invalid values to verify native validation.
- [ ] Check the table at a narrow viewport and confirm horizontal scrolling is available when needed.
- [ ] Run Lighthouse on both updated pages and attach actual reports/screenshots.
- [ ] Record any remaining issues and fixes.

## 8. Conclusion

The source-level accessibility improvements for the Student Portal and Student Registration and Results pages have been implemented. The changes add skip navigation, visible keyboard focus, explicit high-contrast colours and clearer form guidance while preserving the original semantic HTML and form/table requirements.

Manual keyboard testing and Lighthouse audits must still be completed in a browser. Those results should be entered above before the task is marked fully verified.
