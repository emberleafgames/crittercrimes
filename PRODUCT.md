# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users
Board gamers and families who hear about Critter Crimes (conventions, social posts, the Boston FIG Figgie win, BoardGameGeek) and land on the game's page on emberleafgames.com. They want to know what the game is, whether it looks fun, and how to get it. *(Inferred from the page and project notes; not yet confirmed by Brian.)*

## Product Purpose
Critter Crimes: A Central Park Syndicate is an asymmetric dice and worker-placement board game for 1–5 players (60–90 min, ages 13+) by Ember Leaf Games. The page builds anticipation and collects emails for the Kickstarter launch.

## Positioning
Cute critters as 1930s mobsters in a hand-illustrated Central Park: each critter has its own ability, Day/Night rounds, crimes pulled simultaneously at night, and the Bark Ranger patrolling.

## Operating Context
The page is built as a self-contained HTML file and embedded in Squarespace through a Code Block (iframe srcdoc). Images are served from the Squarespace CDN or jsDelivr (this repo). The source of truth lives on Brian's PC under `Mr Capone\Website Logistics\Critter Crimes Page`.

## Capabilities and Constraints
- Email signups post to a Google Apps Script webhook (`source` field tells which form).
- 5-second signup pop-up, hidden for 14 days once closed, never shown after a signup.
- Links: Explore the Table (3D viewer), YouTube pitch video, BGG, Instagram, Facebook, Contact.
- Nothing goes live without Brian's approval.

## Brand Commitments
- Box art and wordmark: watercolor illustration with gold art deco linework (stepped corners, fan sunbursts, concentric arches). Brian wants the site to bring out this watercolor art deco style.
- Humor voice: mob puns ("rap sheet", "aiding and abetting", "Signed, O. Capone").
- Characters: Owl Capone, Tommy Lucheese, Tony Shellprano, Vixcent Mangano, Lucy Guciano, the Bark Ranger.

## Evidence on Hand
Boston FIG 2026 Figgie winner (Hobby). Box art, character portraits, card art, map strip, meeple photo, component spread renders. No reviews or testimonials yet; don't invent any.

## Product Principles
1. The artwork leads; the page frames it.
2. Every section ends in a clear way to join the list.
3. Keep the playful mob voice.
