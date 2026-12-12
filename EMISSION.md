# AevCoin emission schedule

Computed from six constants, designated 2026-12-12. Every number here is produced by
`make_repo.py`; none is typed in.

## Constants

- cap: 21,000,000 AEV = 21,000,000,000,000 base units at 6 decimals
- block interval: 6 seconds
- epoch: 100,800 blocks = 604,800 seconds = 7 days
- first epoch pool: 50,000 AEV = 50,000,000,000 base units
- halving interval: 210 epochs = 1,470 days = 4.02 years

## Schedule

| Halving period | Epochs | Subsidy (AEV/epoch) | Period total (AEV) | Cumulative issued (AEV) | Years from genesis | % of cap |
|---|---|---|---|---|---|---|
| 0 | 0–210 | 50,000 | 10,500,000 | 10,500,000 | 4.02 | 50.00 |
| 1 | 210–420 | 25,000 | 5,250,000 | 15,750,000 | 8.05 | 75.00 |
| 2 | 420–630 | 12,500 | 2,625,000 | 18,375,000 | 12.07 | 87.50 |
| 3 | 630–840 | 6,250 | 1,312,500 | 19,687,500 | 16.10 | 93.75 |
| 4 | 840–1,050 | 3,125 | 656,250 | 20,343,750 | 20.12 | 96.88 |
| 5 | 1,050–1,260 | 1,562.5 | 328,125 | 20,671,875 | 24.15 | 98.44 |
| 6 | 1,260–1,470 | 781.25 | 164,062.5 | 20,835,937.5 | 28.17 | 99.22 |
| 7 | 1,470–1,680 | 390.625 | 82,031.25 | 20,917,968.75 | 32.20 | 99.61 |
| ∞ | — | — | — | 21,000,000 | — | 100.00 |

## Why the interval is 210 epochs

sum over k of 210 epochs × 50,000 AEV ÷ 2^k = 2 × 10,500,000 = 21,000,000 AEV = the declared
cap.

An interval of 210,000 epochs does not close. It places the first halving at 4,024.6 years, by
which time emission would have issued 500 times the declared cap, and the cap itself would be
reached at epoch 420, 8.05 years from genesis. The value 210,000 is the Bitcoin figure in
blocks; here it is epochs, so it must be divided by the blocks in an epoch before it can be
used.

A per-block reading of the same figure is also closed out: 50 AEV per block is 5,040,000 AEV per
epoch, which exhausts the cap in 4.17 epochs, about 29.2 days.

## Distribution inside an epoch

```
50,000,000,000 base units ÷ 100,800 blocks = 496,031 with remainder 75,200
75,200 blocks per epoch carry 496,032 base units and 25,600 carry 496,031
```

Check: 75,200 × 496,032 + 25,600 × 496,031 = 50,000,000,000 base units, which is the epoch pool
exactly, with no remainder and no unassigned units.

## Recompute it

The repository carries `src/facts.json`, `src/paper.md`, `make_repo.py` and `check_repo.py`, so
nothing below is taken on trust.

```sh
python3 make_repo.py             # writes the 7 published files into out/
python3 check_repo.py            # recomputes every figure, resolves every route, reads every name
python3 check_repo.py --selftest # each cell must name the edit that breaks it
for f in README.md EMISSION.md SUPERSEDED.md CITATION.bib LICENSE paper/aevcoin-waterchain.md figures/layer-map.svg; do
    cmp -s "$f" "out/$f" || echo "DRIFT $f"
done
```

The loop compares the published copies with the bytes the generator writes. It prints nothing
while the two agree.
