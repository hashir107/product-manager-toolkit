# Design Tokens for Prototypes (bring your own)

[assets/starter.html](../assets/starter.html) ships a neutral Tailwind theme so prototypes look consistent without any brand. To make prototypes look like your product, replace the values below once and keep the class names.

## Record your source
Write down where your tokens come from so the next person can revalidate them:
- Theme file: `<path to tailwind.config.js or tokens file>`
- Component styles: `<path to stylesheet or component library>`
- Commit inspected: `<sha>`, date `<YYYY-MM-DD>`. Deployment equivalence not verified.

## Loading it in a prototype
- Script: `https://cdn.tailwindcss.com/3.4.17` (check your viewer's CSP allows it), then `tailwind.config = {...}` with your theme.
- Component styles go in `<style type="text/tailwindcss">` so `@apply` works.
- Fonts: use system fonts, or a web font your viewer allows.
- Dark mode follows the system theme plus an optional `data-theme` attribute (see the starter).

## Tokens to replace
| Token | Starter value | Use |
|---|---|---|
| `brand` / `-dark` / `-light` | `#2563eb` / `#1d4ed8` / `#93c5fd` | Primary buttons and links (light variant in dark mode) |
| `accent` | `#f59e0b` | Highlights, hovers, the "New" badge |
| `green`, `red`, `orange`, `yellow` | Tailwind-like | Success, danger, warning, caution |
| `menu.dark` / `menu.contrasty` | `#1f2937` / `#111827` | Top bar and toasts |
| neutral steps | Tailwind neutral plus 150/250/750/850 | Grey scale |
| `fontSize.smplus` | `0.925rem` | Field labels |

## Component class map
`box` (header, sections, footer), `btn` (`primary`, `danger`, disabled), `tag` (`ok`, `warn`, `bad`, `dim`), `field`/`fgrid`, `seg` (segmented control), `note` (`ok`, `warn`, `bad`), `stepper`, tables, `toast`, `dialog`. Mirror your real components' spacing and radii in these classes.

## Pitfalls
- **Never name a prototype class after a Tailwind utility** (`.grid`, `.flex`, `.hidden`, `.table`, `.container`…) and `@apply` that utility inside it: Tailwind throws "circular dependency" and drops the whole component layer, leaving an unstyled page. Use names like `.fgrid`.
- One failing `@apply` (unknown class) also drops the layer: check the console for `CssSyntaxError`.
- Icon-font kits are often not on a viewer's CDN allowlist: use small inline SVG icons.
- Keep `contrast-more:` variants when copying colour helpers.
- The "New" badge is a prototype convention, not a product component; say so when presenting.
