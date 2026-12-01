# Blueprint portfolio (Nov 2026)

- [x] Self-host B612 for body text
- [x] One-page portfolio from the CV: profile, 5 roles, 7 projects, education, skills, languages
- [x] Blueprint look: white linework on blue, drawing grid, title-block footer
- [x] Original line drawings of her projects (slider-crank, landing gear, heat exchanger) plus an involute gear pair, reused faintly in the background
- [x] Gearbox kept, redrawn as blueprint linework; balloons link to sections
- [x] Checks: 1328 and 1440 desktop, 375 and 320 phone, hold to assemble, reduced motion, no JS
- [x] Privacy: no email, phone or district anywhere in the shipped files
- [x] New share image

## Review

- `node tests/gears.test.js` passes (595 positions, no overlap, 3.5:1).
- No horizontal scroll at 320 or 375; no console errors.
- Left out until she supplies the right text: "Energy Engineering" (description duplicates the landing gear project) and "Thermodynamics 2" (text cut off).
- Not tested: a physical phone, Safari, Firefox.
- Languages: English is the source (`public/index.html`). After editing it, run `python3 scripts/build-tr.py` to rebuild `public/tr/index.html`; the script stops if a translated phrase changed. Turkish text was machine-drafted and should be reviewed by Duygu.
- Fonts: Michroma (headings), Barlow (body), IBM Plex Mono (labels), each with a Latin Extended file for Turkish letters.
- Deploy: `git push origin main`. Cloudflare Pages project `duygukoyuncu` (Git integration, branch `main`) publishes `public/`; no framework, no build command.
