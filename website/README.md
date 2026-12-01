# Site starter (private toolkit file)

Infrastructure only: data loading with Retry, storage-safe preferences, finite playback with reduced motion and hidden-tab pause, provenance-bearing exports, the data projection and its check, a 404 page and the noindex and footer lines. Copy it into a package's `website/`, then write the package's own UI-SPEC, markup, styles and components. `src/base.css` holds only layout and accessibility defaults that survive 200% and 250% text (skip link, `.stack-grid`, `.pair-list`, `.scroll-region`, 44px controls, reduced motion); every site still writes its own design on top. Use `.pair-list` for label/value facts and `.stack-grid` for card rows so they stack instead of collapsing to a few characters.

Setup: `npm install` (writes package-lock.json), `npm run build`, `npm run check`, `node ../../toolkit/qa/qa.mjs <package>`.
