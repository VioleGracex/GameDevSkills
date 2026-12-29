# Pixel art: making and judging a still sprite

Sources are at the end. **[own]** = learned the hard way on a farm game in 2026: true there, a strong default elsewhere.

## Decide these before the first pixel
| Decide | Rule |
|---|---|
| Pixel size | One for the whole screen. Every sprite, icon and font uses it. Enlarge by whole numbers only |
| Figure height | Fix the main character first, then door, tree, animal and table as multiples of it. A tree is about 3 people tall [own] |
| Viewpoint | One per scene (side, top-down, three-quarter). Fronts of houses stay flat to the viewer |
| Light | One side, usually top left |
| Colours | One shared palette: about 16 to 32 per person, 3 to 5 shades per material [own] |
| Outline | One style for everything: dark shade of the thing's own colour, or none. Never a mix |

## Order of work
Silhouette in one flat colour, then flat materials, then one shadow step, then one light step, then details. Look at game size after every step. A shape that does not read as one flat colour is redrawn, not decorated.

## Faults
| Label | What you see | Fix |
|---|---|---|
| MIXELS | Big and small pixels on one screen | Redraw or convert at the shared pixel size. Never stretch or rotate a finished sprite |
| SOFT PIXELS | Half-clear pixels, blur, smooth fades | Every pixel solid or empty. Import with point filter, no compression |
| JAGGIES | Steps in a curve run 3, 1, 4, 2 | Make the runs grow and shrink evenly: 4, 3, 2, 1, 1, 2 |
| DOUBLES | L-shaped corners in a 1-pixel line | Remove the corner pixel |
| PILLOW SHADING | Light in the middle, dark all round | Choose the light side, shade the form as a solid |
| BANDING | Bands of colour end on the same line and hug the outline | Move the band ends apart |
| STRAY PIXELS | Single dots without a job | Merge into clusters. Keep only eyes, shines, earrings |
| FLAT RAMP | Shadows are the same colour, only darker | Shadows a little cooler, lights a little warmer |
| PURE BLACK / WHITE | Holes or glare next to the rest | Dark brown or navy; cream |
| BUSY GROUND | The hero gets lost | Ground calm, 3 to 8 colours; detail on the things that stand on it |
| REPEATS | The same tile or prop twice in one view | At least 4 versions, plus unique pieces on top |
| PASTED ON | Clean cut-out on clean floor | Flat shadow at the foot, grass over the base |

## Small faces [own]
- An eye is built, not dotted: dark lash line, dark iris touching it, own colour, one lighter tone at the bottom, one light spot in the same place in both eyes.
- Eye size follows the width of **that** face, then age. Never copy the pixels of a big face to a small one.
- Dead = no light spot. Shocked = white all round the iris. Doll-like = too big, big shine. Feelings change lids, brows, mouth and look, never the size of the iris.
- Under about 60 pixels tall, use two or three dark pixels per eye and no white. White makes a child stare.
- No wrinkles or nose lines. Age comes from hair, beard, clothes and posture.

## From an AI picture to real pixels [own]
AI "pixel art" is a smooth picture of pixels: they drift, change size and have soft edges.
1. Ask for a flat magenta background and attach an approved sheet for the pixel style. New people are drawn next to an approved one.
2. Measure how big one drawn pixel is. Convert so **one drawn pixel becomes one game pixel**, taking the colour most of its area agrees on. Never shrink by averaging, never squash to fit a box.
3. Reduce to the shared palette, then clean edges, eyes, mouth and hands by hand in a pixel editor.
4. Keep every raw sheet. Compare the result with it at game size and enlarged.

## Check
```
python S/pixel_check.py still <png or folder> [--colors 32]
```
Then look at it at 1x, at the size on screen, and beside its neighbours. The script does not see bad drawing, light or banding.

## Sources
- Ramps, clusters, outlines: https://www.slynyrd.com/blog (Pixelblog)
- Smoothing curves by moving pixels first: https://pixelparmesan.com/anti-aliasing-fundamentals-for-pixel-artists
- Banding and pillow shading defined (TU Delft paper): https://repository.tudelft.nl/file/File_65d43acd-9779-4eab-999b-9bcd4f0a96a9 (read as a search summary only)
- pixnote.net's glossary mixes up jaggies and hue shifting: do not use those two entries
