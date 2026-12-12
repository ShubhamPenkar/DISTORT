# Pilot source review

[Selection bias and acceptance profile](selection.md)

Each record has one outcome. Failure counts are first exits in the order shown. A rejection can reflect a missing reference or a conservative filter, not a bad source. Only unique category-key matches proceed to screenshot checks. Downloaded files cached for exploration do not change the screening denominator.

| First outcome | Horizontal | Vertical | Total | Definition |
|---|---:|---:|---:|---|
| CSV unavailable | 0 | 0 | 0 | CSV absent after retrieval attempts |
| CSV encoding | 0 | 0 | 0 | Unable to parse the text or CSV |
| CSV structure | 0 | 0 | 0 | Expected two columns throughout |
| row count | 209 | 41 | 250 | Outside 2–30 data rows |
| blank category or unit | 1 | 0 | 1 | Missing normalized category or measure header |
| duplicate category | 0 | 0 | 0 | Category key not unique after normalization |
| non-numeric | 29 | 12 | 41 | Missing, unparseable or nonfinite value |
| mixed units | 0 | 0 | 0 | Mixed percent and plain numeric notation |
| nonpositive or constant | 82 | 132 | 214 | Not eligible for all three positive cuts or no variation |
| no reference | 1321 | 1276 | 2597 | No ChartQA training table keyed by the same measure header and category set |
| ambiguous reference | 64 | 493 | 557 | Multiple candidate references. Values were not used to break ties |
| orientation | 9 | 21 | 30 | ChartQA type disagrees with Chart-to-Text bar or column metadata |
| annotation structure | 104 | 6 | 110 | Expected one annotated bar series |
| annotation lengths | 0 | 0 | 0 | Category, value, box or color count differs from row count |
| annotation category | 103 | 48 | 151 | Annotation labels do not form the expected one-to-one set |
| annotation value | 255 | 218 | 473 | At least one category has a conflicting or unreadable value or percent unit |
| duplicate table | 0 | 0 | 0 | Same normalized category–value mapping as a prior candidate or pilot source |
| image missing | 0 | 0 | 0 | No screenshot available |
| image decode or color | 0 | 0 | 0 | Screenshot decoding or sample parsing failed |
| bar bounds | 1 | 1 | 2 | Nonpositive bounding box or box outside screenshot |
| color format | 11 | 0 | 11 | Unsupported reference color encoding |
| bar pixel | 25 | 17 | 42 | A bar center differs from the reference by more than 25 in a color channel |
| duplicate image | 0 | 0 | 0 | Same image hash as a pilot or previously accepted image |
| pass | 386 | 335 | 721 | All applicable checks passed |

[Source IDs, hashes, outcomes and passing splits](integrity.json) · [Methods](README.md)
