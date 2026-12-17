# roadkill

Finding out where and when animals die on city roads, so that something can be done
about it. The animals in question are the ones a city has most of: raccoons, skunks
and squirrels.

Started 2026-12-17. First step: look at data that already exists before building anything.

## Data

Toronto publishes every 311 request since 2010 ("311 Service Requests - Customer
Initiated", open.toronto.ca, Open Government Licence - Toronto). Among them are
requests to pick up dead wildlife: about 10,000 to 16,000 a year since 2013.

Each request has the time it was made, a status, a ward, and either the two streets of
an intersection (about a quarter of them) or the first three characters of a postal code.

What it does not have:
- **Species.** A raccoon, a skunk and a pigeon are all "wildlife".
- **Cause.** Hit by a car, or sick and died beside the road: no difference here.
- **Time of death.** Only when somebody reported it, mostly in the morning.
- **A road, necessarily.** Some "intersections" are two park trails.
- 2010 to 2012 are incomplete, and November and December 2021 are missing.

Only Toronto has been looked at so far.

## Tools

Python 3, standard library only. `-I` keeps Python from loading code out of the
current folder, which matters next to downloaded files.

- `python3 -I tools/fetch` downloads the yearly files into `data/raw/` (93 MB; not in git).
- `python3 -I tools/extract` writes all dead-animal requests into `data/dead_animals.csv`
  and warns if a request type was renamed again.
- `python3 -I tools/hotspots` tests whether the same intersections come back year after year.
- `python3 -I test/test_tools.py` runs the tests.

## Findings

See [FINDINGS.md](FINDINGS.md).
