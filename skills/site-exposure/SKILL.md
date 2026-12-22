---
name: site-exposure
description: Interpret a site overlay with explicit coverage, spatial accuracy and uncertainty limits.
---

# Site exposure screening

1. Define the footprint version, coordinate system, assessment date and hazard scenario. Record layer publisher, edition, resolution, units, coverage and missing-data rules.

2. Validate geometry, axis order and a known reference point. Use an appropriate projected system for area. Separate boundary contact from overlap and dissolve overlapping features before summing.

3. Measure valid coverage and exposed area separately. Report the denominator for every percentage. Show unknown territory and avoid extrapolating into it.

4. Check the overlay visually against the source. Request higher-resolution data or field verification where uncertainty changes the decision.

## Scope

Requires supplied measurements or GIS tools. Exposure does not estimate damage or certify site safety.

## A corridor touches a hazard boundary

Separate boundary contact, overlap length and buffered area. Use a documented engineering width before turning a line into an area.

**Review exercise**

A 4 km alignment touches a flood polygon at one point with no segment inside.

Report the contact and zero interior length under this geometry. Check survey precision and any construction footprint before concluding exposure is immaterial.
