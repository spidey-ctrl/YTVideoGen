# Story 02 Preview Stills & Asset Look Review

Open every image listed below (all located in `out/story_04/stills_review/`) and write your verdict JSON to `out/story_04/stills_review/verdict.json`.

## Reference Video Frames (for style & 2.5D Look quality baseline)
- `out/story_04/stills_review/ref_05.png`
- `out/story_04/stills_review/ref_18.png`
- `out/story_04/stills_review/ref_35.png`

## Story 02 Hero Object
**"the two-tubed canvas safety hood"**

## Representative Stills to Judge
1. `out/story_04/stills_review/s01_0045.png` — *s01 ("In 1916, Garrett Morgan pulled a canvas hood over his head...")*: Morgan at tunnel portal pulling two-tubed canvas safety hood over head; eyes clear inside transparent mica viewport.
2. `out/story_04/stills_review/s03_0031.png` — *s03 ("Two years earlier, Black inventor...")*: Morgan in his 1914 workshop behind workbench resting hand gently on top of safety hood on wooden stand.
3. `out/story_04/stills_review/s04_0034.png` — *s04 ("...Garrett Morgan patented that hood in nineteen fourteen.")*: Workbench top with safety hood at left, clean patent drawing sheet & red wax seal stamp at right.
4. `out/story_04/stills_review/s06_0036.png` — *s06 ("...until he hired a white actor to sell it.")*: Booth reverse shot with Morgan behind booth left, actor in boater hat center, buyer right, holding safety hood.
5. `out/story_04/stills_review/s07_0027.png` — *s07 ("...Big Chief Mason Plains disguise...")*: Morgan in Plains disguise tunic & feathered headband beside tent, holding safety hood.
6. `out/story_04/stills_review/s08_0027.png` — *s08 (Buyer speaking: "Who trusts two hanging tubes?")*: Skeptical white buyer in bowler hat left speaking with open mouth & pointing across booth toward safety hood suspended high on wooden display rack right (hanging tubes and lower sponge cup clearly dangling above counter).
7. `out/story_04/stills_review/s10_0031.png` — *s10 ("Inside a smoke-filled tent, Morgan stayed twenty minutes...")*: Cutaway interior smoke tent with billowing dark upper smoke, ember brazier, hooded Morgan calmly holding golden pocket watch, clean blue floor air wisps around lower sponge cup.
8. `out/story_04/stills_review/s12_0033.png` — *s12 ("Then, on July twenty-fourth, nineteen sixteen...")*: Moonlit Lake Erie surface, 3D intake crib pier & brick vertical shaft descending through geological clay/rock strata into a lantern-lit 3D brick-arched subterranean tunnel below lakebed.
9. `out/story_04/stills_review/s13_0048.png` — *s13 ("...workers under Lake Erie struck natural gas.")*: Damp brick tunnel interior, soot-smudged miner in cap & bib overalls swinging pickaxe at cracked clay seam as yellow-grey gas hisses out.
10. `out/story_04/stills_review/s16_0032.png` — *s16 ("That night, Cleveland police woke Morgan...")*: Moonlit Cleveland front porch; brass-buttoned policeman in cap holding glowing lantern pointing, Morgan in open coat over striped nightshirt at glowing open doorway.
11. `out/story_04/stills_review/s19_0037.png` — *s19 (Morgan speaking inside hood: "Stay close, and stay low.")*: Hooded Morgan crouched low with bent knees foreground speaking clearly with open mouth visible inside transparent mica viewport; crouched hooded companions behind.
12. `out/story_04/stills_review/s21_0040.png` — *s21 (Bystander speaking: "How did they breathe down there?")*: Woman bystander foreground right speaking with open mouth & gesturing toward Frank carrying slumped survivor across his shoulders while wearing the two-tubed hood.
13. `out/story_04/stills_review/s24_0049.png` — *s24 ("...while twin side tubes joined behind his waist...")*: Rear waist view of Morgan in cutaway tunnel showing rear canvas flap tucked under coat, twin corrugated side tubes uniting at leather/brass Y-junction, single lower floor tube entering pale-blue floor air band.
14. `out/story_04/stills_review/s26_0035.png` — *s26 ("A wet sponge at that opening cooled incoming air...")*: Cutaway ECU of lower flared brass sponge cup inside pale-blue clean floor air band with blue drops & porous wet sponge.
15. `out/story_04/stills_review/s28_0035.png` — *s28 ("Exhaling lifted a top ball valve...")*: Cutaway crown showing inner rubber exhaust pipe, upward push arrow beside Morgan's face, and lifted red-banded valve ball off its seat.
16. `out/story_04/stills_review/s34_0025.png` — *s34 ("Inside that tunnel, the two-tubed canvas safety hood rescuers doubted saved lives.")*: Finale at dawn portal mirroring s01: beaming Morgan resting hand proudly atop complete safety hood mounted on wooden exhibition floor stand, with Frank, bystander, and humbled rescuer behind.

## Checks to Grade (`PASS` or `FAIL`)
Write `out/story_04/stills_review/verdict.json` with schema:
```json
{
  "verdict": "PASS" | "FAIL",
  "checks": {
    "placeholder_text": {"verdict": "PASS" | "FAIL", "notes": "..."},
    "text_inside_frame": {"verdict": "PASS" | "FAIL", "notes": "..."},
    "hero_object": {"verdict": "PASS" | "FAIL", "notes": "..."},
    "shows_what_is_said": {"verdict": "PASS" | "FAIL", "notes": "..."},
    "captions_clear_of_face": {"verdict": "PASS" | "FAIL", "notes": "..."},
    "contact": {"verdict": "PASS" | "FAIL", "notes": "..."},
    "reference_quality": {"verdict": "PASS" | "FAIL", "notes": "..."}
  },
  "findings": []
}
```
Note on `captions_clear_of_face`: captions render at ~62–78% down the frame; verify speaker/character faces sit comfortably above that lower-third band (`< 55%` vertical height). For every FAIL, list exact still filename, what you saw, and whether `builder` or `director` should fix it.
