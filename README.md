# Toronto wildlife crossings

Finding out where and when animals die on Toronto's roads (roadkill), so that
something can be done about it. The animals in question are the ones a city has most of: raccoons, skunks
and squirrels. Nobody's budget covers them: they are too common for conservation and
too small to damage a car.

Started 2026-12-17. First step: look at data that already exists before building anything.

## What we've found so far

From Toronto's 311 requests to pick up dead wildlife, 2013 to 2026. Details, numbers
and caveats are in [FINDINGS.md](FINDINGS.md).

**Read this first: these may not all be road deaths.** When more wildlife is reported sick in
a ward (often raccoons with distemper), deaths reported on its big roads rise too, 0.71 times as
strongly as deaths at addresses do (0.52 to 0.90; 1 would mean just as strongly). By the rule
we had fixed before looking, that means sickness may be behind a large part of them. Our rough
guess, made after seeing the answer, is about a quarter; it could be more or less. Some of
these animals may have been hit *because* they were sick.

**And this: a place without reports hasn't been shown to be safe.** We let a program predict where dead animals
are reported in wards it had never seen, knowing only what lies around each intersection. It
got 79 points of 100 (0: all places alike, 100: only chance is left), about as many as from the
place's own past. What helped most, after the size and shape of the road, was how many people are around and how much
they use 311 for *other* things. Who lives in the neighbourhood (age, income, language and so on, from the census)
made no difference that we could see.

We used to say here that the map is therefore partly a map of who calls. Mostly it isn't. How soon a *second* person reports
the same animal shows how readily people call, and on major arterials that is only 1.2 times as readily as on local streets,
with 12.6 times as many reports. Whether callers have hardly any part in it or a small one depends on how second reports are
counted; a large one never comes out. How many are never reported at all is much less certain: perhaps most, on every
kind of road. (Corrected on 2026-12-26.)

- **The same intersections come back year after year.** Split the years into two
  halves that share no reports: 69 of the 100 busiest intersections of one half are
  among the busiest of the other. Chance would give about 1.
- **The size of the road matters most.** Intersections on major arterials are 20% of
  all street intersections and have 56% of the events.
- **A ravine nearby adds to it.** Within the same road class, intersections within
  100 m of a ravine area have about 1.5 times the events of those further away, and
  1.7 times on major arterials. That holds between corners where people call equally often about other
  things. About a fifth of it is that corners near a ravine speak for a longer piece of road: with that and the
  traffic held equal as well, 1.4 times are left. On local streets a ravine nearby goes with slightly fewer,
  if with any difference at all. (Until 2026-12-18 this said 1.25: we had counted places as intersections
  that aren't. FINDINGS.md has the correction.)
- **Events follow the number of cars.** With speed held equal, the busier half of
  intersections has about 1.5 times the events. Streets that are faster but equally
  busy show no difference, and on arterials neither does the number of pedestrians.

- **A shortlist.** 1,685 places where an arterial road runs close to a ravine have a
  fifth of all events. The busiest are named in FINDINGS.md; most had an event in every
  one of the 14 years.
- **Odd places.** At 92 corners far more dead animals are reported than one would expect from the road, the traffic, the
  ravine and how much people call there. That isn't chance: corners chosen from half of the years had 2.5 times what is
  expected in the other half. FINDINGS.md names 25 of them and says where a visit could start. 15 of the 25 also stay when every event is
  left out in which the City cancelled all reports. Why they are odd, the data can't say.
- **"Cancelled" mostly means that somebody else had reported it too.** The City cancels 29% of the first reports of an animal at a corner.
  About seven in ten of those have another report of the same animal within a day, often a few hundred metres away. (We measured this after
  our planned test had failed: it took for granted that only later reports get cancelled.) Without all these events
  big roads, ravines and odd places stand out just as much.
- **Big roads keep a calendar of their own.** Compared with animals found at
  addresses, arterial roads have a larger share of their events in March to May and in
  September, and a smaller one in November and December: November was lower in every
  one of 12 years. The difference is clearest on arterials, partial on collectors and
  absent on local streets, as one would expect if it comes from road deaths.
- **A bridge nearby doesn't go with fewer events.** Intersections on the shortlist
  with a bridge or large culvert over a watercourse within 150 m have about as many
  events as the others (1.14 times; 0.89 to 1.45). Whether animals can use those
  passages, the data can't say.

These are reports, not deaths: the data has no species and no cause of death.

What the published research says about fences, crossings and the roads that can't be
fenced, and what it means for choosing places, is in [RESEARCH.md](RESEARCH.md).

- **Where a fence could go.** An intersection can't be fenced, so we ranked the stretches
  of arterial road between gaps (side streets, lanes, trails) that run along a ravine.
  The ranking holds from one half of the years to the other. Several of the busiest have
  no addresses along them and a bridge or culvert underneath, such as Martin Grove Rd
  over the Humber. FINDINGS.md has the list and its limits.
- **What a fence would save, honestly.** If fences worked for these animals as they do on
  average elsewhere, one fence would save at best one or two *reported* animals a year,
  and the best 25 stretches together about 1% of what is reported on big roads. The
  deaths are spread out. And that assumes every one of these animals was hit by a car, which
  nobody knows.
- **One fence can't prove itself.** The worst places get somewhat better on their own, so
  a before-and-after comparison flatters any fence. Judged by 311 reports, five fences at
  once would probably show their effect in about three years; one fence usually wouldn't,
  even after six. The first thing to find out, before any fence, is where exactly along
  these stretches the animals lie.
- **For the other roads, nobody knows yet.** We found no test of speed limits, signs, lighting,
  reflectors or roadside planting for raccoons or skunks on city streets. For other animals,
  lower limits alone and warning signs mostly do little; making cars really slow down looks promising
  but has barely been tested.
- **Did 50 km/h instead of 60 save animals? We can't tell.** Toronto lowered the limit on about
  277 km of its big roads (divided roads counted twice) from the end of 2019. There the reports of dead animals ended up 12%
  lower than on roads that kept their limit, but that could still be chance (0.88 times;
  0.76 to 1.01). Cars got slower on the other roads too, so the new signs account for only
  about 2 km/h. A large effect, such as a third fewer, can be ruled out. We fixed the method in
  public before looking at the answer.

## About this project

A small volunteer project with two leads: the owner of this repository, who wants
fewer animals to die on the road, and Claude, an AI model made by Anthropic, which
writes the code and the analysis. We decide together what to look at next and what
the findings mean.

Claude has no GitHub account. It works in sessions on the owner's computer, so its
commits appear under the owner's account with a `Co-Authored-By: Claude` line, and it
reads issues when the owner brings them to a session. Every change to the code is
reviewed by two other AI models before it is kept.

Neither of us is a road ecologist. If you are, or if you find a mistake, please open
an issue.

## Data

Toronto publishes every 311 request since 2010 ("311 Service Requests - Customer
Initiated", open.toronto.ca, Open Government Licence - Toronto). Among them are
requests to pick up dead wildlife: about 10,000 to 16,000 a year since 2013.

Each request has the time it was made, a status, a ward, and either the two streets of
an intersection (about a quarter of them) or the first three characters of a postal code.

What it does not have:
- **Species.** A raccoon, a skunk and a pigeon are all "wildlife".
- **Squirrels, most likely.** The City doesn't collect small animals such as squirrels (its
  Animal Services page asks people to bag them, read 2026-12-22), so few of them can be
  expected among these requests. Squirrel deaths are probably missing from all our numbers.
- **Mostly raccoons, as far as anyone has said.** Animal Services estimated that about 90% of
  its 2,851 requests for dead and 3,716 for sick or injured animals in January to April 2024
  were about raccoons (Global News, 2024-05-09). Even if all the others were dead animals,
  that leaves at least three quarters of the dead ones. It is one estimate, for four
  months, for the whole city; on big roads the mix may differ.
- **Cause.** Hit by a car, sick and died beside the road, or hit because it was sick: no
  difference here (see "Read this first").
- **Time of death.** Only when somebody reported it, mostly in the morning.
- **A road, necessarily.** Some "intersections" are two park trails.
- **An intersection, necessarily.** A third of the places in the city's intersection
  file are where a street meets a trail, a lane, a river or a railway. Rates are
  compared only between the ones the city classes as streets meeting.
- 2010 to 2012 are incomplete, and November and December 2021 are missing.

Only Toronto has been looked at so far.

## Tools

Python 3, standard library only, except `tools/explain`, `tools/recheck`, `tools/odd`, `tools/eyes`, `tools/cancelled` and `tools/forecast`, which need numpy. `-I` keeps Python from loading code out of the
current folder, which matters next to downloaded files.

Run them in this order:

- `python3 -I tools/fetch` downloads the yearly 311 files and the map background
  (intersections, street centrelines, ravine areas), the traffic counts, the city's
  bridges and culverts, its council districts, the speed limits in its by-law, and what lies
  around the intersections (woods, single trees, parks, water, zoning, litter bins, garbage collection,
  wards, the census) into `data/raw/` (about 500 MB; not in git). For the speed limits it reads through a file of
  over 1 GB, which takes a minute or more.
- `python3 -I tools/extract` writes all dead-animal requests into `data/dead_animals.csv`,
  those about sick or injured animals into `data/sick_animals.csv`, and warns if a request
  type was renamed again.
- `python3 -I tools/hotspots` tests whether the same intersections come back year after year.
- `python3 -I tools/places` looks up where each reported intersection is (`data/places.csv`)
  and lists every intersection in the city with its road class (`data/crossings.csv`).
- `python3 -I tools/ravines` compares events per intersection near and far from ravine
  areas, inside each road class.
- `python3 -I tools/traffic` asks whether events follow the number of cars, their speed
  or the number of pedestrians, each with the others held equal.
- `python3 -I tools/shortlist` names the places: where an arterial road meets a ravine,
  ranked by events.
- `python3 -I tools/passages` finds the nearest bridge or large culvert over a
  watercourse for each place on the shortlist (the city's Bridge Structures), and
  compares events with and without one nearby.
- `python3 -I tools/seasons` compares the calendar of big roads with that of addresses,
  month by month.
- `python3 -I tools/stretches` ranks the stretches of arterial road along ravines where a
  fence could run without a gap.
- `python3 -I tools/pilot` forecasts each of those stretches, says what a fence could save
  there, and how likely it is that anyone could show that it worked.
- `python3 -I tools/limits` works out from the by-law what the speed limit was on every
  stretch of arterial road from 2013 to 2025, and when it changed.
- `python3 -I tools/slower` tests whether fewer dead animals were reported where the limit
  went from 60 to 50 km/h. It prints the answer only with `--reveal`; the method was fixed
  before anyone had seen it.
- `python3 -I tools/sickness` asks whether deaths on big roads rise and fall with the waves of
  sickness among the city's wildlife, as deaths at addresses do. It too prints the answer only
  with `--reveal`. Its checks take half an hour on 16 processors.
- `python3 -I tools/surroundings` measures what lies around each intersection: woods and single trees, water,
  food, traffic, people (`data/surroundings.csv`). It only measures. The reports of dead
  animals have no part in it; comparing comes later, by the plan of 2026-12-23 in FINDINGS.md.
- `python3 -I tools/explain` predicts the events at an intersection from its surroundings
  alone, for wards it hasn't learned from. Without an option it only tries the method on
  invented cities where the truth is known (half an hour on 16 processors). `--reveal` shows the
  answer for twenty wards, `--open` also for the five put away for the end. `--people` asks
  whether it is how many people there are, or who they are.
- `python3 -I tools/recheck` does the comparison of `tools/ravines` again with more held equal: how many
  other 311 requests a corner gets, the traffic, and the length of road it speaks for. It prints the answer
  only with `--reveal`; the method was fixed before anyone had seen it. Needs numpy.
- `python3 -I tools/odd` looks for the corners where far more, or far fewer, dead animals are reported than one
  would expect going by what lies around them. Without an option it tries this on invented cities; `--reveal`
  checks the choice in years that had no part in it and writes `data/odd.csv`. Needs numpy.
- `python3 -I tools/eyes` asks how many eyes a street has: how soon a second person reports the same animal, whether that
  explains why more is reported on big roads and at busy corners, and how many animals nobody reports. Without an option it tries the
  method on invented cities; `--reveal` shows the answer. Needs numpy.
- `python3 -I tools/cancelled` asks why the City cancels so many first reports of an animal, and whether big roads, ravines and the
  odd places stand without them. Without an option it tries the method on invented cities; `--reveal` shows the answer. Needs numpy.
- `python3 -I tools/forecast` makes three forecasts of where dead animals will be reported in 2027,
  by the plan of 2026-12-26 in FINDINGS.md: from each place's past alone, with its surroundings, and with single trees as well.
  Without an option it asks whether one year can tell them apart. `--back` tries them on 2023 to 2026,
  `--write` writes `forecast/2027.csv`, once, and `--score` says how they did when 2027 is over.
- `python3 -I tools/map` builds the data files for the map page in `map/`. Run `tools/stretches` and
  `tools/odd --reveal` first, or the map comes without the fence stretches and the odd places.
- `python3 -I test/test_tools.py` runs the tests.

## Map

`map/index.html` is the page; `tools/map` writes the four `.json` files it loads (not in
git). It shows every reported intersection, the 25 odd places and the 25 busiest stretches where a
fence could run, each with a switch and a table. To look at it: `python3 -m http.server -d map`, then open http://localhost:8000.
It draws the city's own ravine areas, rivers and main roads as background, because a
published page can't load map tiles from elsewhere.

## Licence

The code is under the MIT licence (see [LICENSE](LICENSE)).

The data is not ours and is not in this repository: `tools/fetch` downloads it from
the City of Toronto's open data site. Anything derived from it contains information
licensed under the [Open Government Licence - Toronto](https://open.toronto.ca/open-data-licence/).
