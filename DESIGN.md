# Design notes (revision 3)

## Idea

One timber instrument wraps the room: a 30 in walnut worktop runs unbroken along Walls D and A and
reappears as the sculpted desk on Walls B and C. A clear 7 in band sits above the worktop; the library
floats above that line. The desk stays still while the screens, keyboard, chair and walking pad move
around it. Walls B and C and the ceiling stay plain.

| Element | Material | Why |
|---|---|---|
| Counter, library, desk | Dark walnut (each surface changeable) | Warmth against black equipment, good on camera |
| Gap backing band, media panel, trunking | Graphite | One calm line that separates counter from shelves |
| Hardware, shelf details | Brushed brass | Small highlights |
| Sofa | Charcoal boucle, cognac leather cushions | Absorbs sound, quiet behind the founder |
| Walls | Warm greige | Soft light bounce |

## What changed in revision 3

| Request | What the model does |
|---|---|
| Monitor arms like real arms | Three two-link arms on wall plates. No vertical tracks. Screens push back to the walls or pull up to 10 in forward |
| Nothing unasked on Walls B and C | Slat panels removed. Doors, window, speakers, lights and electrical items remain |
| Plain ceiling | Fan only. Cove ledge and downlights removed |
| Screens on Wall A not boxed in | Side walls below the book shelf removed. Television and tall screen sit on a thin flat panel |
| Finishes changeable later | Seven separate surfaces, set in `finishes.json` |

## Carried over from revision 2

Continuous counter with a consistent gap; 23 compartments on Wall D; the existing AC centred on Wall D;
one-piece sofa that gives a 36 x 79 in flat surface with the back cushion off; three 32 in monitors; under-desk
keyboard platform that doubles as a lapboard; walking pad stored under the Wall B wing; five ways to work.

## Deferred by you

Workstation detail, computers, screens and lighting design. The room light in the model is a placeholder with
no fitting. Asset detail has not been upgraded yet.

## Assumptions to replace with real figures

* **AC:** 39 w x 12 h x 9 d in, 4 in below the ceiling. Only its position at the centre of Wall D came from you.
* **Arm travel:** 20 in up and down. See below.
* **Your height:** 5 ft 9 in. It sets the standing and walking screen and platform heights.
* **Gap height:** 7 in (shelves start at 37 in), matching the underside of the television.
* **Sofa depth:** 36 in. The window-side section stays 30 in.
* **Walking pad:** middle of your 48-55 x 20-24 x 4-6 in ranges.

All of these are sliders in the Design tab.

## Judgement calls

1. **The desk has no drawer pedestal or middle leg** so the walking pad can store under it. It needs a hidden
   steel stiffener, end panels and wall cleats.
2. **PS5 Pro lies flat in the corner** behind the centre screen. This frees the desktop but runs warmer.
3. **Tower sits on the Wall B wing past the left monitor**, 3 in further along than before so a pulled-forward
   screen clears it. The headphones moved to the end of the wing.
4. **Microphone:** the desk boom cannot reach standing height, so it parks; use a headset when standing.
5. **Soundbar under the television**; the behind-sofa position stays selectable.
6. **Wall A shelves are 10 in deep from 77 in up**, clear of the soundbar's upward drivers.
7. **Entrance door hinged on the desk side, opening in.** Confirm on site.
8. **Wall D display bay and the two columns under the AC** fall outside the original 23-36 in width range.

## Decide before building

* **Monitor arms.** Without tracks, height comes from the arm alone. A plain wall arm lifts about 13 in and a
  sit-stand wall arm about 20 in. With 20 in the screens sit about 2 3/4 in below ideal while walking. Check
  each arm's reach (about 22 in needed), folded depth and weight rating. MSI does not publish the side screen
  weight.
* **MacBook.** Open, it hides part of the right screen when seated, and it is in the way when that screen is
  pulled forward. Close it or move it along the desk.
* **Keyboard arm.** The platform travels about 22 in and rises about 18 in above the desktop. Ordinary keyboard
  trays move 7-14 in; the largest found listed 22 in. Plan on custom steelwork and test it for bounce.
* **Graphics card.** At 240 Hz the centre screen takes two of the RTX 4090's four display engines. Three
  monitors plus the TV need five. Run the centre at 120 Hz when the PC also drives the TV.
* **Wall-hung library.** About 240 kg of books as drawn, plus joinery, with nothing resting on the counter.
  A carpenter must design the fixings into masonry.
* **Sofa and cabinets.** A one-piece sofa is hard to move, so the cabinets behind it become deep storage. It
  may need to be built as one cushion over a two-part frame to get through the door.
* **Walking.** The chair has to roll to the open floor. Walking pads add heat, noise on microphone and about
  350 W of load (estimate).
* **Air conditioning.** Check your unit can handle summer plus about 1.5 kW of equipment heat, and that the
  shelves below it do not block the airflow.
* **Room sound.** Removing the wall panels leaves fewer soft surfaces. Revisit if calls sound echoey.

## Not covered

Structural fixings, electrical load and protection design, battery enclosure safety, acoustic and daylight
simulation, fire safety and cost.

## Product figures used

MSI MPG 321URX 718 x 418 x 69 mm without stand, 6.7 kg, DisplayPort 1.4a, two HDMI 2.1, USB-C 90 W.
MSI MAG 325QF E18V 713.9 x 420.1 x 61.1 mm, DisplayPort 1.4a, two HDMI 2.0b. Samsung HW-Q990F bar about
1232 x 71 x 138 mm. PS5 Pro about 388 x 89 x 216 mm. 75 in QN90F class TV about 1670 x 957 x 28 mm.
Confirm against the units you buy.
