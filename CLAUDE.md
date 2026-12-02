# Stickman — LOCKED character design & narrator (v1)

This character is locked. Every future scene must use it exactly as defined.
The reference is `character_sheet.png` / `character_sheet.svg`.
The code that draws it is `stickman.py` (`draw_stickman(pose, x, y, scale)`). Draw the character with this function only; don't redraw it by hand.

## Spec (do not change)
- **Body colour:** Stick Red `#E0262B` for the head, torso, arms and legs. This is the only body colour.
- **Accessory:** one blue baseball cap, Cap Blue `#1F5FD1`: a dome, a top button and a brim facing forward. It is the only accessory.
- **Head:** a solid red circle, radius 1u (24px at scale 1). No face or features.
- **Lines:** 10px at 24px/u (≈0.42u), with round caps and joins. No outlines, gradients or shading.
- **Proportions:** torso 4u, legs ≈4.6u, height ≈10.7u to the top of the cap. Arms and legs each have 2 segments (elbow and knee).
- **Cap by view:** the brim shows from the front, 3/4 and side, and points the way he faces. From the back only the dome shows.
- **Never add:** clothes, other accessories, facial features or more colours.

## Using it in scenes
- Built-in poses: front, 3q, side, back, walk, run, jump, wave, sit.
- To add a new pose, add an entry to `POSES` in `stickman.py`. Keep R, STROKE and both colours unchanged.
- Scale the character uniformly with `scale` only. Never stretch it.
- Background props must use neutral greys or other non-red, non-blue colours so the character stays distinct.

## Narrator voice (LOCKED)
- **Voice A, warm female:** Kokoro voice `af_heart`, American English (`en-us`), speed `0.9`. The reference is `narrator_sample.mp3`.
- Generate every line of narration with `narrate.py` (`narrate(text, out_path)` or `python3 narrate.py "text" out.mp3`).
- Keep the delivery calm and gentle. Don't change the voice, language or speed, and don't add music under the voice unless asked.
