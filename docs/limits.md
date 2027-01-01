# Limits

- **No switch between light and dark on the page.** The theme has no script. `COLOR_SCHEME` sets one look for all
  visitors.
- **E-mails** are those of allauth.
- **The pages of allauth's headless mode** are your own, so the theme has nothing to do there.
- **Logos of providers** come from [Simple Icons](https://simpleicons.org). Brands that do not allow it, such as
  Microsoft and LinkedIn, have their name only.
- **Forms with widgets of other packages**: text fields, selects, checkboxes and files have the look of Basecoat. A
  widget with markup of its own needs its own stylesheet, for example in `STYLESHEETS`.
- **The fonts of the styles** are not included. Basecoat leaves them to the project, so pages have the font of the
  system. Set `--font-sans` and `@font-face` in your own stylesheet.

Some colours differ from Basecoat, because text needs a contrast of 4.5 to be read easily:

- Red in light mode is one step darker, for buttons that remove something and for errors.
- Red words on a button are a little darker while the mouse is on it, and lighter in dark mode.
- Grey text on the grey page around the sign-in card is slightly darker.
- Hints in empty fields are a little darker, and lighter in dark mode.

Tested are the engines of Chrome, Firefox and Safari in their current versions on Linux. The stylesheets use
`light-dark()`, `oklch()` and `color-mix()`, which browsers have since May 2024.
