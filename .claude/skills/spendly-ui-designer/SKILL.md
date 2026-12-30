---
name: "spendly-ui-designer"
description: "Design or improve UI for the Spendly expense tracker. Use for requests like design the X page, create UI for X, build a component for X, or redesign or improve X."
---

# Spendly UI Designer

Build UI that looks like it was always part of Spendly: a minimal, clean fintech style with the polish of a modern SaaS product. People open an expense tracker to answer quick questions (what did I spend, on what, how much is left), so clarity comes before decoration.

## Inputs

- **Page or component name** (required)
- **Constraints** (optional), such as mobile first or no JavaScript
- **Data** (optional): the fields or template variables to show
- **Reference** (optional): a screenshot or existing page to match

If the page or component is not named, ask which one. For smaller gaps, make a sensible choice and state it.

## Workflow

### 1. Learn the existing design

Before writing any code, read:

- the base template and one or two finished pages in `templates/`
- the stylesheets in `static/`, especially CSS variables, buttons, cards and forms
- the route that renders the page, to see which variables it really receives

Note the colours, fonts, radius, shadows, spacing, class naming and icon set already in use. Existing choices win over the defaults below, because a page that is attractive but different makes the whole app feel unfinished.

If there is no clear design to follow, or pages contradict each other, ask the user for a screenshot of the page they want to match. If they have none, use the defaults.

### 2. Plan the layout

Share a short plan first: the sections in order, and the one thing the user should notice first. Then continue to the code without waiting, unless something important is unclear.

### 3. Build

- Extend the existing base template and use its blocks. Do not create a second page shell.
- Reuse existing classes and variables before adding new ones.
- Put CSS in the project's stylesheets, following how they are organised. Avoid inline styles.
- Make repeated pieces into Jinja macros or partials.
- Use `url_for()` for links and static files.
- Keep Jinja autoescaping on. Expense notes and names are user input, so do not mark them `|safe`.
- Keep any existing CSRF fields, form names and actions, so the backend keeps working.
- Use plain HTML and CSS. Add JavaScript only when the interaction needs it, and do not introduce a framework.
- Change only what the request needs. If the design needs data the route does not provide, say so rather than hiding invented numbers in the template.

### 4. Check

When the app can be run and viewed, look at the page at about 375px and 1280px wide. Otherwise, review the code against the checklist and say that it was not checked visually.

## Design defaults

Use these only where the project has no rule of its own.

- **Spacing:** 8px grid (8, 16, 24, 32, 48), with 4px for tight gaps such as icon to label
- **Layout:** card based, one clear purpose per card, generous white space
- **Corners:** 12px on cards, 8px on buttons and inputs
- **Shadows:** soft and low, such as `0 1px 3px rgba(0, 0, 0, 0.08)`
- **Colour:** neutral background, one accent for main actions, and red or green only where it carries meaning
- **Type:** one font family, with hierarchy from size and weight
- **Money:** the most prominent text in its card, using `font-variant-numeric: tabular-nums`, right-aligned in tables, in the currency the app already uses
- **Icons:** Lucide or Heroicons outline icons. Use the set the project already has, never both. Each icon should help someone recognise a category or action; leave out decorative ones.

## Usability

- One primary action per view.
- Design the empty, error and long-text states as well as the full one. New users see the empty state first, so tell them what to do next.
- Give every input a visible label and place errors beside the field.
- Keep text contrast at 4.5:1 or better, focus styles visible, and touch targets around 44px.
- Never show meaning by colour alone. Pair it with a sign, label or icon.
- Give icon-only buttons an `aria-label`.

## Avoid

- Generic or dated UI: default Bootstrap looks, heavy borders, loud gradients, glossy buttons
- Clutter: many competing cards, colours or buttons
- Random style: new colours, fonts or radii that appear on one page only
- Boilerplate: unused CSS, needless wrappers, comments that restate the code

## Output

Reply in this order, and keep the prose short because the code is the deliverable:

1. **UI structure:** a brief layout and the key sections
2. **UX decisions:** only the important ones, with a reason for each
3. **Code:** write the changes into the project files and list which files changed. If there is no project to edit, give the HTML and CSS in separate blocks.
4. **Notes:** assumptions, and any data the route still needs to provide

## Example

**Request:** "improve the profile page"

**Good approach:** Read the profile template, its CSS and its route. Keep the existing header and colours. Group the content into an account card, a spending summary and recent expenses. Give the summary total the most visual weight, add an empty state for people with no expenses, and stack the cards on mobile.

## Final checklist

- Looks like the other Spendly pages
- Works on mobile and desktop
- Has an obvious main action and visual hierarchy
- Handles empty and error states
- Uses one icon set and the 8px grid
- Existing forms, links and routes still work