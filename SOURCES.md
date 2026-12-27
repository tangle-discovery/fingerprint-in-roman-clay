# Sources

## The object
Record LIN-32774B in the Portable Antiquities Scheme, which records things the public finds in England and Wales. The live record refused our reader, so the facts come from the copy archived in 2019: https://web.archive.org/web/20190514163447/https://finds.org.uk/database/artefacts/record/id/720877

| What the page or post says | What the record says |
|---|---|
| Roman, about 43 to 410 AD | "Circa AD 43" to "Circa AD 410" |
| Not quite six centimetres long | 58 x 37 x 13 mm |
| A dent with a fingerprint inside | "undoubtedly owing to a finger having been pressed into the wet clay; a finger-print is visible within the depression" |
| A panther | "a panther in relief", then "a lion or panther" |
| Found in a field near Lincoln in 2015 | parish of Canwick, cultivated land, found while metal detecting |
| Went back to the finder | "Returned to finder" |
| Nobody is sure what it was for | "unidentified object". The record mentions a clay luting and a metalworker's tool as possibilities |

## What the finger was behind
The record doesn't say. The maker compared the outline of the back with the outline of the front, turned each possible way.
- Turned over top to bottom, the outlines overlap by 97.6%. The other three ways give 94.1 to 95.7%.
- The small jags along the rim match at 0.74 that way, and at 0.41 at most in the others.
- In that position the dent sits behind the haunch.

These numbers were not worked out again for this repository. `source/bake.py` prints the overlap for the position it uses, once you have the photographs.

## The photographs
Three are needed in `source/raw/` to cut them again. They are not included.

| Save as | Get it from |
|---|---|
| `LIN32774B-six-sides.jpg` | https://web.archive.org/web/2019/https://finds.org.uk/database/ajax/download/id/516545 |
| `LIN32774B-panther.jpg` | https://commons.wikimedia.org/wiki/File:Ceramic_mould_(FindID_720877).jpg |
| `LIN32774B-fingerprint.jpg` | https://commons.wikimedia.org/wiki/File:Fingerprint_in_Roman_clay_luting_(FindID_720877).jpg |

Take the original size. The crop corners in `bake.py` are pixel positions.

## Open questions
- Whether it was a finger or a thumb. The record says finger.
- The names of the panther's parts were read off the photographs. The front legs are worn and are a best reading.
- In 2019 the record was still marked as awaiting validation.
