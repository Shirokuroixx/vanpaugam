# vanpaugam.com — 100 retro-futuristic UI & usability upgrades (Dec 16, 2026)

Built as an add-on layer: `_build/retro.css` and `_build/retro.js` (loaded on every page),
plus build-time changes in `_build/build.py`. No URLs changed. All motion is off under
`prefers-reduced-motion`; decorative layers switch off in high-contrast / forced-colors modes.

## Atmosphere (1–15)
1. Faint CRT scanline layer over the dark theme
2. Soft vignette at the screen edges in the dark theme
3. Phosphor-cyan text selection color
4. Cyan text caret in every input
5. Cyan `accent-color` for native checkboxes, radios and range sliders
6. One-time-per-visit CRT power-on flash (dark theme, motion allowed)
7. Phosphor glow on page titles in the dark theme
8. RGB-split chromatic hover on the VAN PAUGAM wordmark
9. Blinking terminal cursor after the wordmark
10. Retro horizon grid glowing behind the footer
11. Phosphor hairline on top of the footer
12. Konami code unlocks "overdrive" CRT mode (stronger scanlines, RGB fringe)
13. Styled boot banner in the browser console for curious visitors
14. Antialiased type rendering in the dark theme
15. Theme flag set before first paint, so the effects never flash in the wrong theme

## Navigation & header (16–30)
16. Scroll-progress beam along the bottom of the sticky header
17. Header gains a glass edge and shadow once the page is scrolled
18. Loading beam sweeps the header when you click to a new page
19. Current page in the menu gets a glowing phosphor dot
20. Mobile menu items cascade in when the menu opens
21. Page behind the mobile menu no longer scrolls while it is open
22. Command palette (Ctrl/⌘ + K or /) to jump to any section
23. Palette filters as you type, with arrow-key and Enter control
24. Palette can toggle the theme and jump back to the top
25. Keyboard shortcut overlay on `?`
26. Two-key "go to" shortcuts (G then H, B, W, P, M, V, C, A)
27. Shortcuts never fire while typing in a field or when a modifier key is held
28. Rewind (◀◀) back-to-top button after you scroll down
29. Skip link restyled as a terminal prompt, still first in tab order
30. Hover and touch prefetch of internal pages (speculation rules where supported) for faster clicks

## Buttons, links & focus (31–42)
31. Cyan double-ring focus outline with glow for keyboard users
32. Buttons press down physically on click/tap
33. Light sweep across buttons on hover
34. Neon depth shadow under primary buttons in the dark theme
35. Animated scan underline on link hover inside articles
36. External links in articles marked with ↗
37. Tooltip labels on icon-only social links
38. No grey tap flash on mobile; a cyan press state instead
39. Theme toggle announces the new theme to screen readers
40. Mobile browser bar color follows the site theme (`theme-color`)
41. Theme follows the system setting live until you choose one yourself
42. Larger tap targets for footer links on phones

## Articles (43–62)
43. "Contents" panel on long articles (4+ sections), collapsible
44. Section numbers (§01, §02…) beside article headings
45. Every article heading gets a stable anchor and a copy-link button
46. Linked sections flash briefly when opened from a link (`:target`)
47. Anchored headings stop below the sticky header
48. Click any article image to view it large in a monitor-style lightbox
49. Lightbox closes with Esc, a click outside or the close button, and returns focus
50. Images fade in as they finish loading
51. Video embeds framed in a CRT bezel with a fixed 16:9 ratio
52. Article video embeds lazy-load (build time)
53. Article images decode asynchronously (build time)
54. Below-the-fold article images lazy-load where they did not already (build time)
55. "End of transmission" sign-off at the end of each article
56. Balanced line breaks on headings
57. Fewer orphan words in paragraphs (`text-wrap: pretty`)
58. Long links and words wrap instead of pushing the page sideways
59. Blockquotes styled as incoming transmissions in the dark theme
60. Image captions in small monospace caps
61. Signal-line horizontal rules with a center node
62. Terminal-style tables and `kbd` keys

## Writing index (63–68)
63. Search box on the Writing page that filters stories as you type
64. Search works together with the year chips
65. Live count readout updates for search results
66. "No match" message with a one-click reset
67. Cards tilt in 3D under the pointer (desktop only)
68. `/` jumps into the Writing search when it is on the page

## Footer & forms (69–80)
69. Live Chicago clock in the footer status line
70. "Signal" meter bars beside the clock
71. Copy button beside the booking email, with a confirmation
72. Toast notifications for copy and status messages (announced to screen readers)
73. Newsletter button shows "Transmitting…" while the form sends
74. Email fields flag a mistyped address only after you leave the field (`:user-invalid`)
75. Phosphor glow on focused fields
76. Monospace placeholders
77. 16px minimum input text on phones, so iOS no longer zooms in
78. "Signal lost" / "Signal restored" notice when the connection drops
79. Footer link lists gain a hover chevron
80. Footer section headings in dot-matrix type

## 404 page (81–85)
81. New "NO SIGNAL" 404 page in the site design (Netlify serves it for missing URLs)
82. Animated test-pattern bars on the 404 (static when motion is reduced)
83. Quick links to Writing, the book, Mixes and Booking on the 404
84. 404 page is kept out of search results (`noindex`)
85. 404 keeps the full header, footer and command palette

## Typography & polish (86–92)
86. Tabular numbers for dates, counts and times
87. Proportional Japanese kerning (`palt`) on Japanese labels
88. Dot-matrix font on Japanese section labels
89. Tighter heading rhythm with balanced wrapping
90. Thin phosphor scrollbars inside scrollable panels
91. Smooth scrolling for in-page links (off when motion is reduced)
92. No sideways scrolling on phones (`overflow-x: clip` safety net)

## Accessibility & robustness (93–100)
93. Every new animation is off under `prefers-reduced-motion`
94. Blur/glass effects drop under `prefers-reduced-transparency`
95. Effects switch off in Windows high-contrast / forced-colors mode
96. Stronger rules and text under `prefers-contrast: more`
97. Print stylesheet: no header, effects or buttons; black on white; link URLs printed
98. Palette and lightbox use native `<dialog>` (focus trap, Esc, background inert)
99. All new controls are real buttons with labels
100. Effects load as separate cached files, so pages stay fast
