# Design: "Gilded Park After Dark" (watercolor art deco)

Source: `watercolor-deco/index.html` (draft, Dec 2026). Built with the Impeccable skill.

## World
The page wears the box: midnight watercolor sky, gold deco linework, Lucy-orange warmth. Sections are watercolor washes that bleed into each other along a ragged paint edge; content sits in gold frames whose stepped corners are traced from the box border.

## Color
| Token | Value | Use |
|---|---|---|
| night | #121a2f | main ground (paint-night.jpg, from the artist's Night.png) |
| teal | #163944 | alternate dark ground (paint-teal.jpg, from Mud.png, darkened) |
| sky | #dfe8ea | light ground, the box art's sky (paint-sky.jpg, from Day.png, softened) |
| gold | #d6a868 | lines, frames, accents on dark |
| gold-hi | #f0d39c | headings on dark |
| gold-deep | #6f461b | gold on light washes (AA) |
| cream | #f4ead6 | body text on dark |
| ink | #16213a | text on light |
| lucy | #e58a3a | warm glow; Dandelion.png for the Day band |
| brick | #7a3424 | Leaf.png, darkened, for the Bark Ranger |

## Type
- Display: Poiret One (thin deco caps/lowercase, closest Google face to the wordmark), with a 0.5–0.7px stroke so it holds on watercolor.
- Labels: Josefin Sans 600, uppercase, 0.14em tracking, never below 12px.
- Body: Jost 400 (Futura-era geometric), 17–19px, 1.6 line height, under ~60ch.

## Components
- `.frame`: border-image of the box-border corner (SVG data URI), gold on dark, deep gold on sky.
- `.fan`: the wordmark's fan ornament above headings (replaces eyebrow labels).
- Arched portrait windows for characters; dawn/night washes for Day and Night phases.
- Buttons: flat gold with an inset double rule; no hard offset shadows.

## Motion
One moment: hero rises in, gold rays turn slowly behind the box, the box tilts toward the pointer. Map strip scrolls (pauses on hover). All off under reduced motion.

## Assets
Section backgrounds are the artist's own painted textures from `Digital Files/Artist Art/Backgrounds/` (Night, Mud, Day, Dandelion, Leaf), cropped inside the painted circle and made into seamless tiles by `watercolor-deco/tools/artist_textures.py`. The paint edge comes from `edge.py`. (`wash.py` made the earlier code-generated washes; no longer used.)
