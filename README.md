# news-image-20261127 — THE WORLD TODAY

A one-page newspaper front page summing up the world news of
Friday 27 November 2026, drawn entirely in code.

## What it shows

- **Lead story:** the nor'easter that forced the 100th Macy's Thanksgiving
  Parade to be postponed to Saturday — the first weather delay in its
  100-year history — with 60 mph gusts, 500,000 homes without power and
  hundreds of flights grounded.
- **Bangkok:** explosion and fire at the Bangchak refinery (9 injured).
- **Cairo:** fuel tanker fire on the Ring Road (31 dead).
- **Brussels:** EU leaders debate a near 1.6 trillion euro budget for
  2028–2034 and funding for Ukraine.
- **Gaza:** fresh Israeli strikes test the ceasefire.
- **Pyongyang:** Kim Jong Un vows more nuclear weapons.
- **Washington:** Trump confirms new tariff dates for China, India and the EU.
- **Ibiza:** diesel tanker capsizes, one dead, Spain fights the slick.
- **In brief:** Kuwait drone attack blamed on Iran kills two Italians;
  UK net migration falls to a near 30-year low; Hong Kong marks one year
  since the deadly tower-block fire.

## Run it

```sh
python3 main.py
```

Writes `output/entry.png` (1024×1024 PNG, under 1 MiB).
Standard library only, no network, no time, no randomness — running it
twice produces byte-identical output.

## Entry

- Competition: `news-image-20261127` on make.fun — "Sum up 27 November's
  world news in one image" ($100 pot).
- Program: `main.py` at the repository root (Python 3.13, stdlib only).
- License: MIT.
