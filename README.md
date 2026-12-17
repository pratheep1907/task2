# Task 02: Implement booking form (practice project, synthetic data)

## Run
Open `site/book.html`. Rebuild: `python build.py`. Test: `python tests/test_form.py` (needs Playwright with Chromium).

## Workflow
`input/practice-data.csv` (24 original rows, unchanged) + `input/electrical-examples.csv` (3 made-up electrical services) -> `build.py` -> `site/`

## Changes since Task 1
Added the booking page, `form.js`, booking links, three electrical examples and form styles. Task 1 test files are not repeated here.

## Tools
Python, HTML, CSS, JavaScript, Playwright. Built with AI assistance (Claude).

## Rules and assumptions
- All fields are required.
- Date must be tomorrow or later (device's local date).
- Time must match the service's `available_slot`.
- Name: 2 to 50 letters, spaces, dots, hyphens or apostrophes.
- Problem description: 10 to 200 characters.
- Form fields other than the service are my assumptions; the brief does not list them.
- Duration is in minutes. The price currency is not given.

## Tests
Results are in `validation.csv`, with screenshots in `tests/`.

## Limitations
Demo only: nothing is sent or saved. Checks run in the browser only, with no server check or double-booking check. JavaScript is required. No screen reader test or physical device test.
