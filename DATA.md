# Data in this folder

The code is under the MIT license (`LICENSE`). These files are not code. They are made from the Vesuvius Challenge's open data and keep its license, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/):

| Files | Made from |
| --- | --- |
| `check/puzzles/*.xz` | The turn-number problem that HerculeX builds from the public sheet prediction of PHerc. 1299, slices 2304 to 3072 (and a small part of it), and HerculeX's own answer to it |
| `pictures/*.png` | One slice each of the public sheet predictions of PHerc. 332, 1203 and 1299, with the traced sheets drawn on top |
| `bench/inputs/PHerc1299-axis.json` | A hand-set centre line of the public scan of PHerc. 1299 |

The changes made: traced with HerculeX, cut to the parts shown, and colored.

Source: Giorgio Angelotti, Stephen Parsons, Sean Johnson, Elian Rafael Dal Prà, Johannes Rudolph, Paul Tafforeau, Alessandro Mirone, Paul Henderson, Hendrik Schilling, Forrest McDonald, David Josey, Youssef Nader, C. Seth Parker, W. Brent Seales. *Vesuvius Challenge - CT Scans of Herculaneum Papyri*. Vesuvius Challenge. https://scrollprize.org/data

Mandatory citation (**EduceLab-Scrolls**):

> Stephen Parsons, C. Seth Parker, Christy Chapman, Mami Hayashida, and W. Brent Seales. 2023. *EduceLab-Scrolls: Verifiable Recovery of Text from Herculaneum Papyri Using X-ray CT.* arXiv:2304.02084. https://arxiv.org/abs/2304.02084

Scans: PHerc. 332 `20251211183505`, PHerc. 1203 `20250820131727`, PHerc. 1299 `20260309130042`. Sheet predictions: `surface-20260413222639-surface-m7`. The test scripts download everything else from the public bucket.
