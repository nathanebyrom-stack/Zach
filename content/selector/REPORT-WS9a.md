# WS9a: selector-data.json (provisional)
Date: 2026-12-01 · Red (facts, model names) with Ruby (specs), seated by the AOE v2 build loop (run 8)
Status: data sourced; selection rules (WS9b) not written. **Not for publication until Nathan signs off.** Not served by the site.

## What's here
- `selector-data.json`: 4 families, 11 models. ATISmirus 80/100/200/300/500/800; ATISacer 55/80/150; ATISferax; ATISlinear.
- Every capacity, radius and stroke is from `content/source/atis-catalogue.html` (ATIS catalogue snapshot, October 2026), family pages https://www.atismanipolatori.com/en/industrial-manipulators/{atismirus,acer,ferax,linear}/. Model → page matched through `atis_images_catalog.csv`. Build loop re-checked all 11 rows against catalogue lines 214–368: all match.
- Units: source is mm; `_m` fields are exact mm/1000; published mm kept in `other`.
- Confidence: 10 High; ATISmirus 800 Medium (its image isn't in the CSV, so the page is inferred from the family section).
- Schema: Nathan's Technical Handover sets none, so the brief's field names are used.

## Handover (Drive) vs source
- Peak capacity and max radius for all six Mirus models: match.
- Acer 55, Acer 150, Ferax: match. **Acer 80: source says 95 kg** (catalogue line 313; also `content/sources.md` E-12). 90 kg is in no source; 80 is the model name.
- Mirus "radius m" (2.1/2.9/2.45/2.45/2.7/2.8) and "capacity at max radius" (60/100/180/200/300/500): **not in any source** (the Handover itself calls them unverified). Left out.
- ATISlinear: source gives 800 kg; Handover says "specialist assessment". Radius and stroke not published (null).

## Acceptance test (365 kg at 2.1 m, drum rotation)
Peak capacity, max radius and stroke leave Mirus 300, 500 and 800 as candidates. No source gives capacity at 2.1 m (no load curves), so the data supports only "candidates for specialist review", which is the Handover's expected result. The unsourced "capacity at max radius" figures would wrongly rule out the 300.

## Gaps
No capacity-versus-radius curves; no minimum radius, tooling allowance, air pressure, duty cycle, centre-of-gravity limits, mounting options, ATEX ratings or per-model rotation/tilt; ATISlinear radius/stroke; the ATISmirus 200 VT datasheet has no numbers.

## Needs Nathan
1. Acer 80 = 95 kg (recommended, sourced).
2. Can Dave or ATIS supply load curves and tooling allowances? Without them the selector screens on peak capacity and max radius only and routes heavy cases to a consultant.
3. Is there a source for the Mirus prototype "radius" and "capacity at max radius" figures? If not, they stay out.
4. ATISlinear: show 800 kg, or keep "specialist assessment"?
5. Which engineer signs off selector results (Dave Ogden?).
