# Puppet rigs (Spine, Unity 2D Animation): match a reference clip

> To plan, build or fix a chibi Spine clip, load the `chibi-spine-animator` skill: it holds the general rules and tools. This page is the detailed history they came from.

Learned on a real character. Start: loose painted parts, outline match with her approved picture 0.80. End: 0.97 at rest, and her idle follows the GIF.

## Two rules that made the difference
1. **Paint layers in place.** Each layer is an edit of the APPROVED picture ("keep only the legs, complete what was hidden, same size, same place"). A sheet of loose parts gives wrong sizes, wrong joints and a different drawing.
2. **The rest pose is the approved picture.** Check it before animating anything. Below about 0.95 outline match, fix the pieces, not the animation.

## Building
- **Layers:** legs, body with skirt, front arm **with the fists on the handle**, far arm, head (plus blink and hurt faces), each weapon alone. Order: far arm, weapon, legs, body, head, front arm.
- **Look at each raw layer alone at 3x.** The painter leaves bits of other parts in it (we found the front arm inside the far-arm layer). A part that is mostly hidden: paint it alone and large, then place it by its joint.
- **Background colour:** green bleeds into blue denim and blond hair. Use magenta for blue or grey cloth. Then cap green at max(red, blue) if nothing on the figure is green.
- **Line up a layer** by searching scale and shift against the approved picture. Compute in floats (8-bit subtraction wraps and gives a false best fit). Blend 50/50 with the picture: any ghosting means not aligned.
- **A limb is ONE mesh** over all its bones, with weights sliding across each joint. Stacked round-ended pieces show as bulges and steps.
- **Hands follow the weapon bone**, arms reach them by IK. Feet are IK targets on the ground, so they cannot slide.
- **Knee and elbow direction:** in a nearly straight limb, a joint placed a few pixels to the wrong side of the hip-ankle line folds the wrong way. Look at the lowest point of the breath, not at rest.
- Contact shadows (hem on thighs, sleeve on jacket) belong to the approved picture: carry them into the lower layer.

## Motion: measure it, do not guess it
1. For each reference frame, find the hip, torso, head and weapon offsets whose rendered rig looks most like the frame (small blurred pictures, least squares).
2. Fit two smooth waves per channel. That keeps the performance and drops the generator's jitter; the loop closes exactly.
3. Copy the blink frames exactly. Hair and skirt trail slightly behind the body.

## The round (repeat until only tiny marks are left)
1. Export rig frames, then `compare_rig.py --ref GIF_FRAMES --rig RIG_FRAMES --output out/idle`.
2. Look at the strip, then full size at rest, the lowest point and the highest point.
3. Draw the faults: `annotate_2d.py draw ... --notes side` (numbers on the figure, notes beside it).
4. Fix the cause, rebuild, compare again. Keep every round sheet.

## Reading the numbers
| Number | Good | Meaning |
|---|---|---|
| Outline match at rest, rig to approved picture | 0.95 or more | pieces and joints are right |
| Outline match, rig to GIF, whole clip | 0.92 or more | thin parts and hair tips cost points fast. The GIF itself was only 0.956 like the approved picture (the rig 0.968), so 1.00 is not the goal: do not bend good art to copy the GIF's drawing errors |
| Gap between outlines | under 0.5% of body height | |
| Travel per band | within 15% | lower = stiff puppet |
| Same path | 0.9 or more | moves at the same moments. Our knee band stayed at 0.79 |

The same offset on every edge, feet too, is placement, not a rig fault. Never report the numbers as "99% the same": say what matches and what does not. Numbers do not see dirty edges, wrong grips or bad faces: eyes do.

## Fault words
`KNEE WRONG WAY` `KNEE BULGE` `ANKLE STEP` `WRONG GRIP` `FAR ARM LOST` `DIRTY SLEEVE` (leftovers of another part) `GREEN TIPS` `HEAD LOW` `FOOT SINKS` `FOOT SLIDES` `STIFF` (travel too small) `BLINK LATE` `OFF-MODEL` (rest pose is not the approved drawing)

## Before calling it done
Loop seam 0, foot slide 0, limb reach below 1.0 (at 1.0 the limb snaps straight), no key colour left, import into Spine complete, and the clip watched moving next to the reference.

## Walk cycles (learned on a real character)
- **One layer set per view.** A walk is seen more from the side than a standing idle. Redraw one contact frame of the clip sharp (feet furthest apart), then paint the layers over that picture. Never bend the standing layers into a walk.
- **Paint each leg on its own**, complete up to the hip. In a contact pose the legs cross under the skirt.
- **Give the fit a first guess for every frame** (near arm forward with far leg forward). Outlines alone cannot tell the near leg from the far one and will swap them.
- A limb hidden behind the body cannot be read. Replace single wild frames with their neighbours.
- **Planted foot:** flat, on one floor line, moving straight back at one constant speed, the same for both feet. The game must move the character at exactly that speed. Check slip and floor height with numbers, then watch it cross a real map.
- The far foot rolls and lifts like the near one, half a cycle later.
- **Leg reach never above 0.995.** If a step is too long, lower the leg tops under the skirt, not the whole body.
- The skirt hem opens on the long step and closes when the legs pass. The near shoulder comes forward with its arm.
- Shoes: everything on the toe side of the ankle belongs to the foot bone, or the shin drags the toe. Mesh at least 14 x 30 per leg, soft knee (about 80 px on a 1050 px figure).
- Count loose bits in every frame (connected areas of the alpha). It must be zero.
- Expect about 91% outline match on a walk and 95% on an idle: the clip turns the chest in depth, a flat puppet cannot. Judge the walk by foot travel, timing and the eye, and say the number honestly.

### Walk faults an outline score does not see (user scored the first walk 5/10)
- **Outline match can go up while the walk gets worse.** It said 91% with a broken shoulder and stiff legs. Always look at two close-up strips, GIF above rig, all frames: shoulders and chest, hips to feet. Print the knee angle per phase.
- **Shoulder:** never slide the arm's pivot to fake a turning chest. The sleeve leaves its socket and shows the hole under it. Weight the sleeve's top to the torso ("sewn"), let the arm turn below it, and paint the jacket body with a CLOSED side, no armhole.
- **Stiff legs = the standing knee never straightens.** Wanted knee bend by phase from heel contact: 8 at contact, 19 at 9%, 13 at 20%, 8 at 34%, 14 at 45%, 36 at toe-off (56%), about 70 to 80 at 75%, 8 again at the next contact. Hip bones of both legs equally long; move each leg top on its own under the skirt.
- **Foot rolls:** heel lands with the toe up 16 degrees, flat by 10%, heel peels off from 30%, 46 degrees at toe-off, 62 while it swings. The ground point (heel, sole, then toe) is what keeps a constant speed, not the ankle.

### Close-up faults of the second walk (user: far shoulder displaced, sleeve stretched, knee squished)
- **Zoom 2x or more on shoulder, sleeve and knee, reference beside rig, before showing anything.** These faults did not move the outline score at all (0.897 before and after).
- **Far shoulder:** a sleeve turning on a fixed pivot pokes out in front of the jacket on the back swing and gives a second shoulder line. Slide its pivot in behind the chest in proportion to the back swing; the jacket front stays one clean line.
- **Near sleeve:** weighting its top to the chest and turning the arm far stretches the cloth. Turn the shoulder less (about 0.7), bend the elbow more, give the cap its own bone at about 0.6 of the turn, and bring shoulder and the back edge of the jacket forward together, as a turning chest does. No dark corner of the jacket may stick out behind the sleeve.
- **Knee:** two bones blended over a soft zone always pinch. Put five helper bones on part of a circle through the bend (starts about 90 px above the joint on a 1300 px figure, ends as far below), key their place and angle from the knee bend, and weight the leg along them. A sharp fold behind the knee only leaves a nick.
- **Measure:** knee thickness against rest (0.96 to 1.02 here), longest and shortest sleeve stretch, pixels of far shoulder outside the jacket (0 while that arm is back).
- Fold-over areas: a renderer that writes empty pixels over painted ones shows false holes. Test alpha before writing.

### Third walk (user: better, but the sleeve covers the collar; audit yourself)
- **Audit region by region before showing:** collar, arms, skirt and knees, feet; 8 moments at 2x, reference above rig (`walk_audit.py`). Write the fault list first, then fix.
- **What must stay on top gets its own layer.** Collar, lapel, bag strap: cut it from the body, same weights as the body, draw it after the sleeve.
- **Shoulder cap stays round and fades into the jacket** (13 px soft edge). Cutting the sleeve hard at its seam gives a pointed corner as soon as the arm swings.
- **Shoes need a toe joint.** A shoe painted at push-off keeps a curled toe while standing. Toes: flat on the ground, bent while the heel lifts (20 to 34 degrees), relaxed in the air. Put the pivot in front of the strap, or the instep pinches.
- **Two outlines on nearly the same line look dotted.** Keep the hidden one about 5 px inside while they cross.

### Fourth walk (user: near shoulder looks too sharp)
- **Only one layer may draw the shoulder outline.** The jacket kept its own painted shoulder corner under the sleeve, and it stuck out as soon as the arm swung forward. Draw the body's corner in by about 11 px so only the round sleeve cap shows.
- **Tint the layers to find the culprit** (body red, sleeve blue, collar green, `walk_shoulder.py`): the layer that owns the corner is visible at once.
- **A corner painted into the cap stays a corner at every angle.** Bend it into a curve with a small smooth warp (about 2 px). Too much (4.5 px) makes a dip when the arm hangs back, so check both ends of the swing.
- **Remove stitch marks from the cap;** they slide over the jacket. Fill them from the clean cloth around them, never from the ink line, or they leave a grey smudge.

### Fifth walk (user: you did not fix what I asked, the fold on the left is so sharp)
- **Find the exact spot before fixing.** Enlarge the user's own crop next to the same crop of the reference and name the spot in words first. "Near chest sleeve" was the front edge of the sleeve, not the shoulder top.
- **Compare one part alone** (`walk_arm_shape.py`): reference arm, rig arm, both outlines on top of each other. It tells at once whether the motion is wrong or only the drawing. Here the outlines matched within a few pixels, so the fault was the art.
- **Folds painted for one pose look wrong in another.** A hard fold line that is fine with the arm back becomes a sharp triangle with the arm forward. Limb art for a rig: soft, neutral folds only.
- **Seam into outline must be one line:** bulge the seam a little, round the place where it meets the front edge, and let the line get thicker slowly.
- **A blurred leftover shadow looks dirty in cel art.** Fill with clean cloth colour, then add one narrow clean shade.
- **Limit every erase to the part you mean.** An erase strip cut the other arm and the part splitter swapped the sleeves.

### Sixth walk (user: extra paint under the collar; the shoulder goes under the collar, think logically)
- **Before choosing which layer is on top, ask what really happens.** Collar and shoulder are sewn to one jacket: when the shoulder comes forward the chest turns and the collar turns too, so they only touch. Layer order alone only hides the fault (sleeve over collar, or sleeve under collar, both wrong).
- **Follow a landmark through the reference** (collar tip, 8 moments). In the reference it moved about 29 px with the shoulder, in the rig about 4. Give that corner its own bone. About 11 px was enough here; 17 px pinched the collar.
- **Paint plain cloth under any part that moves,** or the old copy shows as a double line.
- **Cast shadows go in their own see-through layer with the part that casts them** (dark colour with alpha, drawn over jacket and sleeve). A shadow painted on the cloth below gets cut off when another part slides over it.
- **No stitching on the fading shoulder cap;** it slides over the jacket and reads as extra paint.

### Seventh walk (user: ribbon alone, hair front and back alone; "generate them cleanly, you cutting them makes it horrible")
- **Never slice loose parts out of the finished painting and patch the holes.** Specks, streaks and doubled lines show the moment the part moves. Have every part painted WHOLE as its own picture, in place on the same canvas, on a flat key colour that is not in it (blue for blond hair and skin, green for navy cloth).
- **Head set that worked:** head with a plain hair-coloured base instead of the hairstyle (full forehead, brows, ear), front hair (fringe and side locks), top hair (crown, braid, strands behind the ear), inner back hair as one closed curtain, body without the ribbon, ribbon alone from an enlarged crop. In-place edits landed 97 to 98% on the original with no shift.
- **Order:** back hair, far arm, legs, body, ribbon, near arm, collar, head, top hair, front hair. Fade the front hair's upper edge into the crown below it. A lock that exists in two layers follows the same bone in both.
- **Say what must NOT appear** (buttons on a plain shirt came back until the prompt said none), and match the mean colour of a repainted part to the old one.
- **Loose parts are small pendulums, not sine waves:** drive them with the acceleration of the head or chest, give each its own length, speed (2 to 4 Hz) and damping (about .3), solve it for the closed loop. Tails swing more and later than loops, tips later than roots. Here: ribbon tails about 7 to 10 degrees, locks 4 to 7, fringe 3.
- **Blue key leaves a blue lean in brown ink:** cap blue below green in hair and skin edges.

### Eighth walk: depth, one lock in one layer, a loop without a pause
User: "shadow the leg behind slightly darker", "hair on the face's left side is a mess", "the loop is not seamless", "don't overdo hair, hair behind stays behind".
- **Far limbs darker, always.** Multiply the slot colour: far leg about 20% darker and a little cooler, one more step while the near leg passes in front; far arm about 12%. Skin turns grey or purple if blue is kept higher than green there: keep skin tints warm. Plain slot colour works in every Spine runtime; two-colour tint does not.
- **Contact shadows move with their caster.** Shade under the near sleeve = the sleeve's own shape, dark blue, blurred, about half see-through, shifted a few pixels, weighted to the same bones, faded in only while the arm is in front of the body. Fringe on forehead = the fringe's shape, clipped to skin.
- **A lock lives in ONE layer.** The same wisp painted in front hair and back hair shows two outlines as soon as they swing apart. Front hair ends in finished tips; everything lower belongs to the back piece. No piece may carry an edge cut along the cheek.
- **Back hair is the first slot**, behind arms, jacket and collar. Strands hanging under a braid belong to it, not to the crown.
- **Hair in a calm walk: 1 to 2 degrees.** 4 to 7 looked like wind.
- **Seamless is more than equal first and last keys.** Measure the picture change per frame round the loop: the seam must be like the frames beside it and like the other footfall. Ours paused because both arms turned round on the very frame the foot landed; letting arms trail the legs by 0.08 s helped, but the rest came from the reference: generated GIFs nearly freeze at their own loop point and a faithful copy keeps the hitch. Average head, chest and hip of the two steps (x(t) with x(t + half a loop)) so both steps bounce alike. Measure on the GIF's real background, per body band (head, arms, legs), or the number flatters.
- **Keys, GIF and video on one beat.** 34 video frames from a loop keyed every 1/40 stutters by itself. Use key steps that are a multiple of the frame count (28 frames, 56 key steps).
- **Recolour specks by hue, never by "darken this box"**: look at 6x zoom after every colour fix.

### Ninth walk: an open jacket is its own piece
User: "jacket alone and shirt alone, to get the jacket swaying".
- **Open outer clothes never share a painting with what is under them.** Paint the shirt with skirt complete, and the jacket as an empty shell with a closed outline along both open edges.
- **Upper body turn = edges sliding, not the whole chest moving.** Measured in the GIF as the near shoulder comes forward: near front edge 25 px, far edge 11 px, shirt itself about 7 px (figure 1,100 px tall), so the visible shirt narrows from 56 to 43 px and the pocket turns under the sleeve. All of it runs on the near arm's swing, so it stays in time.
- **Hem trails:** below the ribs each panel hangs on a small pendulum, about 4 degrees each way. Collar and shoulder seam stay on the torso.
- **The far panel slides at the chest only.** At the waist it stays on her and may only swing inward, or a sliver of background opens between panel and skirt.
- **Keep the under-shirt 7 px inside the old outline** wherever the jacket covers it, or it peeks out when the panels move.
- **Shade under the open edge** = the jacket's own shape, dark, about a third see-through, cut to the shirt, on the same bones.
- **No armhole:** keep the approved closed round shoulder on the jacket piece; a painted armhole shows behind a swinging arm.
- Measure both edges and the hem of rig and reference frame by frame; compare path as well as range.

### Approved walk (v10): start the next character from this list
1. Whole paintings, never slices: face, blink, front hair, crown with braid, back hair, ribbon, shirt with skirt, open jacket shell, collar, each arm, each leg.
2. Order back to front: back hair, far arm, far leg, near leg, shirt, jacket shade, jacket, ribbon, sleeve shade, near arm, collar, head, fringe shade, crown, front hair.
3. Far limbs darker; shades move with what casts them.
4. Feet hold the ground; knees bend on a curve; arms trail the legs by 0.08 s; both steps bounce alike.
5. Hair 1 to 2 degrees, ribbon about 4, jacket hem about 4.
6. Check: every frame by eye, 3x zoom on joints and open edges, edges measured against the GIF, change per frame round the loop.

### One piece or separate parts? (researched)
- Spine's own guide: the more you separate, the wider the possibilities; round ends where parts overlap; paint the hidden part; paint limbs straight; keep outlines that must show on both sides of the joint. https://en.esotericsoftware.com/blog/How-to-cut-your-assets-for-animation
- Spine forum team: split arms and legs in two when they will overlap themselves, legs above all; one mesh folded over itself is hard work. https://esotericsoftware.com/forum/d/13393-splitting-too-much-into-different-layers
- Same forum: mesh weights lose volume at strong bends; a helper bone at the joint repairs it. https://esotericsoftware.com/forum/d/7673-best-practices-for-rigging-mesh-joints
- Our rule from this (the 80 degree limit is our own measurement, not from the sources): idle and walk, bends up to about 80 degrees, one piece with helper bones works. Attack, crouch, sit, fall: thigh, shin and shoe, upper arm, forearm and hand as separate parts, painted straight with round overlapping ends. The knee itself is not a part; it is the round end of the thigh or shin.
