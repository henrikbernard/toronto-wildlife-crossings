# Findings

## 2026-12-17: the same intersections come back

`tools/hotspots`, wildlife reports at intersections, 2013 to 2026 (2026 up to November):
48,308 reports, counted as 42,230 events once reports at the same intersection less
than 3 days apart are merged, at 10,374 intersections.

- **Concentrated.** The busiest 1% of intersections (104) have 11% of the events, the
  busiest 10% have 45%. 4,140 intersections had a single event in 14 years.
- **Repeating.** Deal the years alternately into two halves that share no reports. Take
  the 100 busiest intersections of each half (102 and 109 with ties at the cut): 69 are
  in both. Two unrelated sets of that size would share about 1.
- **Seasonal.** Few in January and February, most in September (2025: 60 in February, 605 in September;
  reports at intersections).
- **Which places.** The top of the list is mostly where a big road meets a ravine or
  valley: Bayview at Pottery Rd, Black Creek Dr at Lawrence, Lawrence at Leslie,
  Neilson at Sheppard. (Read off street names; not yet checked on a map.) Two of the
  top four are trail junctions in parks, so not road deaths at all.

What this shows: something about these places is stable. What it doesn't show: whether
that is more animals crossing, more traffic, or simply more people walking past who
report. Big intersections collect more of all three.

## 2026-12-17: on a map

`tools/places` looks each pair of street names up in the city's intersection file;
`tools/map` builds the page in `map/`.

- **91% of events are placed** (38,490 of 42,230, at 9,568 intersections).
- **5% can't be pinned to one spot** (365 intersections): the two streets meet in more
  than one place, further than 150 m apart. Bayview and Pottery Rd, the second busiest
  of all, is one: they meet twice, a kilometre apart. Drawn as rings at each place.
- **4% use names the intersection file doesn't have** (441): mostly expressway ramps and
  renamed trails, among them the busiest of all, Beltline Trl / Rosedale Valley Trl.
- **Places no street reaches are rare**: 49 placed intersections with 143 events have
  only trails, park paths or lines the city files as "Other". One of them (Ashbridges
  Bay Park Rd / Martin Goodman Trl, 78 events) is in the top four, but as a group they
  don't change the picture.
- By eye the busiest circles do sit along the ravines and river valleys (the Don, the
  Humber, Black Creek, Highland Creek, the Rouge). Not measured yet.

## 2026-12-17: the size of the road matters most, ravines add to it

> **Corrected on 2026-12-18.** The comparison below counted places as intersections that aren't
> (a street meeting a trail, a lane or a river). The shape of the result holds, the numbers don't:
> see the section of that date.

`tools/ravines` compares street intersections, reported or not: the 29,139 in the
city's file that have two or more street names and a street reaching them. 38,342
events could be given to them. (Here reports are merged per crossing, not per pair of
street names, so two reports of one animal count once even when they name different
streets of the same crossing. A divided road's events are shared between its crossings.)

**Road class.** More than half of all events are at the sixth of intersections that
lie on a major arterial.

| Biggest street at the intersection | Intersections | Events | Events each | With any event |
|---|---|---|---|---|
| Major arterial | 5,064 (17%) | 21,180 (55%) | 4.18 | 63% |
| Minor arterial | 2,975 (10%) | 8,365 (22%) | 2.81 | 62% |
| Collector | 5,172 (18%) | 4,392 (11%) | 0.85 | 40% |
| Local | 13,374 (46%) | 3,904 (10%) | 0.29 | 21% |
| Expressway or ramp | 1,673 (6%) | 489 (1%) | 0.29 | 5% |
| Lane | 881 (3%) | 13 (0%) | 0.01 | 1% |

(Expressways look quiet here because animals on them are a different kind of request,
"Dead Animal On Expressway", which this count leaves out.)

**Ravines.** "Near" is inside a Ravine & Natural Feature Protection area or within
100 m of one: 21% of intersections.

| Biggest street | Events each, near | far | near / far | 95% interval |
|---|---|---|---|---|
| Major arterial | 5.01 | 3.94 | 1.27 | 1.12 to 1.44 |
| Minor arterial | 3.65 | 2.63 | 1.39 | 1.17 to 1.64 |
| Collector | 0.99 | 0.81 | 1.23 | 1.05 to 1.42 |
| Local | 0.27 | 0.30 | 0.90 | 0.81 to 1.00 |

With road class held equal, intersections near a ravine have **1.25 times** the events
of those further away (1.15 to 1.36). On arterials and collectors it's about a quarter
to two fifths more. On local streets there is no difference.

So what the map suggests by eye is real but modest. The busiest places are mostly on
big roads, and big roads near ravines are somewhat busier still. A ravine by itself,
on a quiet street, doesn't show.

What this can't settle: a major arterial has more traffic, but also more people who
see and report an animal. More events there doesn't have to mean more deaths per
animal crossing. And the protection areas are a legal boundary, which takes in back
gardens along the valleys as well as the valleys themselves.

## 2026-12-17: cars, not speed and not passers-by

> **Checked again on 2026-12-18** with only real intersections of streets compared: the ratios
> moved by 0.02 at most. See the section of that date.

`tools/traffic` joins the compared intersections to the city's latest traffic counts:
16,079 have a daily vehicle count on their main street (10,926 of those with a
measured speed), and 6,145 have their own count of vehicles and pedestrians. "Main
street" is the busiest counted stretch of the crossing's own road class. Without that
rule a crossing on an arterial often gets the speed of its side street, because the
city measures speed mostly on smaller streets.

Faster streets carry more cars, and busy corners have more of everything, so each
question is asked with the other thing held equal: intersections of one road class
are cut into bands of (say) daily volume, and inside each band the faster half is
compared with the slower half.

| Question | Held equal | Ratio, upper half to lower | 95% interval |
|---|---|---|---|
| More cars? | speed | 1.53 | 1.38 to 1.68 |
| Faster? | daily volume | 1.06 | 0.96 to 1.16 |
| More cars? | pedestrians | 1.77 | 1.65 to 1.89 |
| More pedestrians? | vehicles | 1.02 | 0.95 to 1.08 |

- **Events follow the number of cars**, in every road class and whatever is held
  equal. Major arterials by daily volume, in four equal groups: 3.4, 4.4, 5.1 and 7.0
  events each (median 11,300 to 31,300 vehicles a day).
- **Speed shows nothing once volume is held equal.** The typical gap between the two
  halves is about 10 km/h (on major arterials, 53 against 65 km/h for the speed 85%
  of vehicles stay under). By road class the ratio runs from 0.98 (local streets) to
  1.13 (collectors, 0.99 to 1.28), so a small effect on some kinds of street can't
  be ruled out. This says nothing about what a much larger change in speed
  would do, or about how likely an animal is to survive a crossing. It says that in
  this data, streets that are faster but equally busy don't have more reported animals.
- **Pedestrians show nothing on arterials once vehicles are held equal** (1.00 and
  0.98 on major arterials). That weakens the worry that these numbers mostly count
  passers-by. On local streets more pedestrians do go with more events (about 1.4 to
  1.5), so there the worry stands.

Why to be careful: the city counts where it has a reason to (signals, complaints), so
counted places aren't a random sample. A count is one day, or a few. Events are from
2013 on, most counts are recent. A band still has some spread inside it. Speed is
measured mid-block on the busiest street touching the intersection, not at it.

## 2026-12-17: a shortlist of places

`tools/shortlist` lists the intersections where the three findings meet: on a major or
minor arterial, and inside a ravine protection area or within 100 m of one. There are
1,685 of them, 5.8% of the compared intersections, with 7,718 events: a fifth of all.
The busiest 25 have 1,317. The full ranked list is written to `data/shortlist.csv`.

| | Intersection | Events 2013-2026 | Since 2022 | Years with an event, of 14 | Ravine area, m | Vehicles a day |
|---|---|---|---|---|---|---|
| 1 | Black Creek Dr / Lawrence Ave W | 77 | 19 | 14 | 8 | 54,100 |
| 2 | Dufferin St / Finch Ave W | 73 | 24 | 14 | 26 | 45,800 |
| 3 | Lawrence Ave E / Leslie St | 71 | 16 | 14 | 81 | 20,800 |
| 4 | Wilson Ave / Yonge St | 64 | 15 | 13 | 10 | 47,800 |
| 5 | Park Rd / Rosedale Valley Trl | 61 | 19 | 14 | 0 | 9,500 |
| 6 | Bayview Ave / York Mills Rd | 59 | 9 | 13 | 54 | 22,300 |
| 7 | Eglinton Ave E / Leslie St | 57 | 14 | 14 | 7 | 26,000 |
| 8 | Bayview Ave / Lawrence Ave E | 56 | 18 | 13 | 34 | 37,500 |
| 9 | Ellesmere Rd / Morningside Ave | 55 | 12 | 14 | 13 | 24,600 |
| 10 | Bayview Ave / Steeles Ave E | 54 | 24 | 14 | 13 | 43,400 |
| 11 | St Clair Ave E / Warden Ave | 52 | 12 | 14 | 16 | 30,300 |
| 12 | Ellesmere Rd / McCowan Rd | 51 | 13 | 14 | 30 | 42,900 |
| 13 | Eglinton Ave W / Jane St | 49 | 10 | 13 | 0 | not counted |
| 14 | Finch Ave W / Humber River E Branch | 49 | 8 | 13 | 10 | 30,500 |
| 15 | Ellis Ave / The Queensway | 48 | 12 | 14 | 9 | 23,300 |

Nearly all of them had an event in every single year.

Not on this list, because the reports can't be pinned to one crossing: Bayview Ave /
Pottery Rd (86 events; the two streets meet twice, a kilometre apart, both in the Don
valley) and Beltline Trl / Rosedale Valley Trl (125 events; names the city's file no
longer has). Both belong on any list of places to look at.

This is a ranking of where animals were found and somebody called the city. It says
where to go and look. It doesn't say what would help at each place.

Open questions:
- Tell road deaths from other deaths (drop trail and park junctions; compare with the
  distemper outbreaks).
- What could be done at the places on the shortlist? Volume can't be changed, so the
  candidates are what road ecology uses: fencing that leads to an existing culvert or
  bridge, and openings under the road. Which of them already have a culvert or bridge
  nearby? (The city's centreline file marks rivers; bridges need another source.)
  Someone has to go and look: is there a fence, a gap in it, a path worn by animals?
- One model for volume, speed, pedestrians, road class and ravine distance together,
  as a check on the band-by-band comparisons.
- Time: are the arterial events seasonal in the same way as the rest?
- Day of week against garbage collection days.
- The same records for other cities: ask them.

## 2026-12-18: a correction (ravines matter more than we said), and the bridges

**How it was found.** The open question was which shortlisted places already have a
way under the road. The city publishes its bridges (span of 3 m or more) and culverts
(opening of 3 m or more); `tools/passages` picks the 322 that carry a road over a
watercourse or valley and finds the nearest one to each place on the shortlist. The
first run said: places with such a passage within 150 m have 0.59 times the events.
That looked like good news and was wrong. The gap sat entirely within 50 m of the
structures, and most "intersections" that close to a bridge turned out to be the
bridge itself: the city's intersection file has an entry where Lawrence Avenue West
crosses Black Creek.

**What was wrong.** Of the 29,139 places we had been comparing as street
intersections, the city itself classes only 19,647 as streets meeting (its classes
Major and Minor). The other 9,492 are where a street meets a trail, a walkway, a lane,
a river or a railway, or passes over or under another street. Hardly anyone names
those in a report: they are a third of the places and have 2.5% of the events (968
of 38,342). And there are more of them near ravines, where the trails and rivers are:
40% of what we called major-arterial intersections near a ravine, against 15% further
away. Counted as intersections with no events, they made ravines look safer than
they are.

**Corrected.** Every place is still listed with its events (`data/ravines.csv`,
`data/traffic.csv`, now with the city's class), but rates are compared only between
the 19,647 intersections of streets, with 37,374 events.

| Biggest street at the intersection | Intersections | Events | Events each | With any event |
|---|---|---|---|---|
| Major arterial | 4,011 (20%) | 20,763 (56%) | 5.18 | 77% |
| Minor arterial | 2,267 (12%) | 8,196 (22%) | 3.62 | 80% |
| Collector | 4,102 (21%) | 4,288 (11%) | 1.05 | 49% |
| Local | 8,957 (46%) | 3,666 (10%) | 0.41 | 29% |
| Expressway or ramp | 288 (1%) | 459 (1%) | 1.59 | 26% |
| Lane | 22 (0%) | 1 (0%) | 0.05 | 5% |

(The rows are rounded; halves and thirds of shared events make up the last two of the 37,374.)

Within 100 m of a ravine area, against further away, inside each road class:

| | Was | Corrected | 95% interval |
|---|---|---|---|
| Major arterial | 1.27 | **1.72** | 1.52 to 1.94 |
| Minor arterial | 1.39 | **1.53** | 1.30 to 1.78 |
| Collector | 1.23 | **1.34** | 1.17 to 1.55 |
| Local | 0.90 | **0.84** | 0.75 to 0.93 |
| All, road class held equal | 1.25 | **1.52** | 1.41 to 1.65 |

So a ravine nearby goes with about one and a half times the events, not one and a
quarter, and on major arterials with 1.7 times. The distance now reads steadily:
2.93 events per intersection inside a ravine area, 2.59 within 50 m, 2.00 at 50 to
100 m, about 1.8 beyond. On local streets a ravine nearby goes with slightly fewer
events, and that is no longer within the noise.

The traffic findings stand. Run again on the corrected set (12,387 intersections with
a daily count, 8,505 with a speed, 6,010 with their own count): more cars with speed
held equal 1.53 (1.39 to 1.69); faster with volume held equal 1.06 (0.97 to 1.15);
more cars with pedestrians held equal 1.79 (1.67 to 1.90); more pedestrians with
vehicles held equal 1.00 (0.94 to 1.08). Traffic is counted at real intersections, so
there was little to correct.

The shortlist keeps all 1,685 places, because a place that isn't an intersection of
streets can still be one that people name: of the busiest 25, three are of that kind
(marked * by the tool): Bayview Ave / Lawrence Ave E, where one street passes over
the other; East Highland Creek Trl / McNicoll Ave; and Black Creek / Lawrence Ave W,
which is the bridge over the creek. 1,045 of the 1,685 are intersections of streets,
with 7,278 of the list's 7,718 events.

**The bridges, done properly.** Among the 1,045 intersections of streets on the
shortlist, 179 have a bridge or large culvert over a watercourse within 150 m.

| Passage within | Intersections with one | Events with / without, road class held equal | 95% interval |
|---|---|---|---|
| 100 m | 91 | 1.11 | 0.81 to 1.50 |
| 150 m | 179 | 1.14 | 0.89 to 1.45 |
| 250 m | 310 | 1.22 | 1.00 to 1.48 |

There is no sign that a way under the road nearby goes with fewer events. If
anything there are slightly more, which is what one would expect where the road
crosses the valley itself. Of the busiest 25 places, 7 have such a passage within
150 m and 11 have none within 500 m (`data/passages.csv` has the nearest one for
every place).

What this doesn't say:
- That passages don't help. Nothing here tells whether an animal can use any of
  them: a culvert full of water with no dry ledge is no path for a raccoon, and an
  open bridge with nothing guiding animals to it may simply be ignored. Road ecology
  pairs passages with fencing for that reason.
- Anything about smaller culverts and pipes. Those aren't in the city's list.
- Distances are between two points (the intersection, and the one point the city
  gives for a structure), so a long bridge reaches nearer than it seems.

For a visit, the list now splits in two: places where a large opening already exists
close by (Black Creek Dr / Lawrence Ave W, Wilson Ave / Yonge St, Bayview Ave /
Steeles Ave E, St Clair Ave E / Warden Ave), where the question is why animals cross
on top; and places with none within 500 m (Bayview Ave / York Mills Rd, Ellesmere Rd
/ McCowan Rd, Eglinton Ave W / Jane St, the two on The Queensway beside High Park),
where the question is how the valley and the road meet at all.

A note on sources: the city's catalogue also has a "Toronto Raccoon Activity Index"
(bins compromised, raccoon confidence level, proximity to a patio). It was last
updated on a first of April and reads as a joke. It isn't used here.

Open questions, updated:
- Tell road deaths from other deaths (compare with the distemper outbreaks).
- At the shortlisted places: is the passage dry and passable, is there a fence, a gap
  in it, a path worn by animals? Someone has to go and look.
- Smaller culverts: does anyone publish them (the conservation authority, the city's
  stormwater records)?
- One model for volume, speed, pedestrians, road class and ravine distance together.
- Time: are the arterial events seasonal in the same way as the rest?
- Day of week against garbage collection days.
- The same records for other cities: ask them.

## 2026-12-20: big roads keep a calendar of their own

The data has no species and no cause of death. But it does have two kinds of report.
About three in four wildlife reports give no intersection, only a postal area: an
animal found at an address, in a garden, by a house. Some were hit on the street
outside, but many died of something else. Reports at intersections of big roads are
much more likely to be road deaths. If road deaths keep a calendar of their own, the
two should differ month by month. `tools/seasons` compares them, 2013 to 2025.

Share of each group's events by month, all years together (%):

| | Events | Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Arterial intersections | 27,440 | 3.2 | 3.1 | 6.3 | 7.7 | 10.2 | 10.0 | 11.6 | 13.1 | 15.1 | 11.2 | 5.5 | 3.1 |
| Collector | 4,037 | 3.2 | 2.9 | 5.6 | 7.3 | 8.5 | 9.7 | 11.7 | 12.9 | 16.4 | 12.0 | 6.4 | 3.3 |
| Local | 3,444 | 3.6 | 2.8 | 5.5 | 6.5 | 7.7 | 9.4 | 11.8 | 13.8 | 14.6 | 12.3 | 7.5 | 4.4 |
| Addresses (reports) | 122,676 | 3.1 | 2.9 | 5.3 | 6.8 | 9.2 | 10.6 | 12.1 | 13.0 | 13.8 | 11.6 | 7.7 | 3.9 |
| Expressways (reports) | 2,384 | 3.7 | 3.2 | 7.6 | 12.8 | 14.8 | 10.2 | 8.5 | 7.8 | 10.0 | 10.0 | 6.2 | 5.1 |

Year by year, each month's share of the street group's events over its share of
address reports: the median over the years, and in how many years it was above 1.

| | Arterial | Collector | Local |
|---|---|---|---|
| Mar | 1.26, 11 of 13 | 1.04, 8 of 13 | 1.04, 8 of 13 |
| Apr | 1.11, 10 of 13 | 1.10, 9 of 13 | 1.03, 7 of 13 |
| May | 1.10, 11 of 13 | 0.89, 5 of 13 | 0.82, 4 of 13 |
| Jun | 0.96, 2 of 13 | 0.86, 4 of 13 | 0.88, 4 of 13 |
| Jul | 0.96, 3 of 13 | 0.94, 6 of 13 | 0.97, 5 of 13 |
| Sep | 1.10, 12 of 13 | 1.21, 12 of 13 | 1.02, 7 of 13 |
| Nov | 0.72, 0 of 12 | 0.83, 2 of 12 | 0.98, 6 of 12 |
| Dec | 0.80, 1 of 12 | 0.85, 2 of 12 | 1.09, 9 of 12 |

(The other months are near 1 and go either way. November and December have 12 years
because the city's file has no wildlife reports at all for November and December 2021.)

- **On arterial roads, relatively more animals die in spring (March to May) and in
  September, and fewer in November and December**, than at addresses. November was
  lower on arterials in every one of the 12 years, December in 11, September higher in
  12 of 13, March in 11. A month that comes out on the same side nearly every year
  isn't one odd year.
- **It runs with the size of the road.** Clearest on arterials, partly on collectors
  (September, November and December, but not clearly spring), and not at all on local streets,
  whose calendar looks like that of addresses. That is what one would expect if the
  difference comes from road deaths, and it fits the earlier finding that on local
  streets more pedestrians go with more reports: many reports there may not be road
  deaths at all.
- **It doesn't depend on how reports are counted.** Address reports can't be merged
  (they have no street), so arterial events were compared with raw address reports.
  Counting arterial reports raw as well, or dropping cancelled requests on both sides
  (often duplicates), gives the same months on the same sides: November 0 of 12 every
  time, September and May 11 or 12 of 13, March 11 of 13.
- **Expressways have a calendar unlike any of the others**: more than a quarter of
  their requests in April and May. Perhaps different animals; the data doesn't say.

What it may mean. Studies of roadkill generally tie its peaks to mating and to young
animals leaving their mothers. Raccoons mostly mate from January to March, and their
young go off on their own in late summer and autumn, which would fit March and
September. On the other side, a conference abstract on raccoons in Ontario (Wildlife
Disease Association, 2016; we have read only a summary of it,
https://programme.exordo.com/wda2016/delegates/presentation/190/) reports that raccoons
submitted in winter were more likely to test positive for distemper, which would fit
addresses having more of November and December. None of this is shown by our data,
which has no species and no cause of death.

What it is good for. If anything is done for a season (signs, messages to drivers,
temporary measures, visits to the shortlisted places), the months when big roads take
the largest share are March to May and September. It also gives a first handle on
the oldest open question: telling road deaths from the others. Reports at local
streets look like reports at addresses.

Two things about the data, found on the way:
- **November and December 2021 are missing** from the city's file: no wildlife
  report of any kind, at an intersection or an address. The old request types end in
  October 2021 and the new ones begin in January 2022. Every tool that counts years
  counts 2021 as a full year; the shortlist's "years with an event" is the one most
  affected, by a little.
- **Since 2022 fewer reports give an intersection**: 29.2% of wildlife reports in 2013
  to 2021, 23.1% in 2022 to 2025, after the change of request types. So yearly totals at
  intersections and at addresses can't be compared across 2022, and a rise in address
  reports since then (which news reports of distemper in Toronto's raccoons might
  suggest) can't be read from this file. The comparisons above are made inside each
  year, so they aren't affected.

Not found: anything about the day of the week. Arterials, collectors, local streets
and addresses all have about 13% of their reports on each weekend day and 14 to 15%
on a typical weekday, which is about people reporting, not animals. Garbage collection days differ by area, so that
question needs the city's collection calendar.

Open questions, updated:
- Tell road deaths from other deaths. The calendar is one handle; a second could be
  where: address reports by postal area against the length of arterial road in it.
- At the shortlisted places: is the passage dry and passable, is there a fence, a gap
  in it, a path worn by animals? March to May and September are when it matters most.
- Smaller culverts: does anyone publish them (the conservation authority, the city's
  stormwater records)?
- One model for volume, speed, pedestrians, road class and ravine distance together.
- Day of week against garbage collection days (needs the collection calendar by area).
- Expressways: why April and May?
- The same records for other cities: ask them.

## 2026-12-20: where a fence could go (stretches, not corners)

The research (RESEARCH.md) says fences are what reduces road deaths, that deaths move to
where a fence stops, and that short fences do poorly. An intersection can't be fenced:
the cross street is a gap. So `tools/stretches` ranks stretches instead: runs of one
arterial street between two gaps, where a fence could run unbroken. A gap is any
street, lane, ramp, trail or walkway joining at the same level; lines that pass over or
under, and creeks, rivers and railways, are not gaps. Reports name intersections, so
each event is shared among the arterial segments meeting at the place it names, and a
stretch collects its share from its two ends plus everything named at places inside it.

- Toronto's 9,379 arterial segments make **8,072 stretches** between gaps. Most are
  short: half are under 100 m, about one in ten 300 m or more. 1,149 are at least 250 m
  long, and **283 of those run mostly (half or more of their length) within 100 m of a
  ravine area**. Those 283 are ranked, by events a year per km of stretch, 2013 to 2025.
- **The ranking holds.** Made again from alternate years (no report in both halves), the
  two orders agree closely (rank correlation 0.83), and 15 stretches are in the top 25
  of both halves.
- The busiest 15:

| | Stretch | Length | Events a year | Per km | Addresses along it | Bridge or culvert on it |
|---|---|---|---|---|---|---|
| 1 | Sheppard Ave E: Meadowvale Rd to Twyn Rivers Dr | 382 m | 3.0 | 7.9 | 100% | |
| 2 | Yonge St: York Mills Rd to William Carson Cres | 355 m | 2.2 | 6.1 | 100% | |
| 3 | Martin Grove Rd: Westhumber Blvd to Milkwood Ave | 478 m | 2.9 | 6.0 | 0% | bridge over the Humber River |
| 4 | The Queensway: Colborne Lodge Dr to Ellis Ave | 603 m | 3.6 | 5.9 | 0% | |
| 5 | Sheppard Ave E: Twyn Rivers Dr to Rainbow Ridge Ave | 333 m | 1.9 | 5.7 | 100% | |
| 6 | Mount Pleasant Rd: Roxborough Dr to Whitehall Rd | 378 m | 2.1 | 5.6 | 100% | |
| 7 | Bathurst St: Codsell Ave to Hinder Area Trl | 353 m | 2.0 | 5.5 | 0% | culvert over the Don River |
| 8 | O'Connor Dr: Glenwood Cres to Sandra Rd | 252 m | 1.3 | 5.0 | 100% | |
| 9 | Steeles Ave E: Conacher Dr to Bayview Ave | 385 m | 1.8 | 4.8 | 0% | bridge over the Don River E Branch |
| 10 | The Queensway: Claude Ave to Colborne Lodge Dr | 572 m | 2.7 | 4.7 | 100% | |
| 11 | Bayview Ave at the Lawrence Ave E ramps | 553 m | 2.6 | 4.7 | 100% | bridge over the Don River |
| 12 | Bayview Ave: Nesbitt Dr to Pottery Rd | 357 m | 1.7 | 4.6 | 0% | |
| 13 | Bayview Ave: Clearcrest Ave to Steeles Ave E | 378 m | 1.7 | 4.5 | 100% | bridge over the Don River |
| 14 | Steeles Ave E: Bayview Ave to Tarbert Rd | 397 m | 1.7 | 4.2 | 0% | bridge over the Don River E Branch |
| 15 | Birchmount Rd: Ashtonbee Rd to Bertrand Ave | 274 m | 1.2 | 4.2 | 100% | culvert over Massey Creek |

  The full ranked list, with every stretch in the city, is in `data/stretches.csv`.
- **The most fenceable of them** are the ones with no addresses along them (so no
  driveways in the city's file) and a way under the road already: Martin Grove Rd over
  the Humber (3), Bathurst St over the Don (7), Steeles Ave E either side of Bayview
  over the East Don (9, 14). The Queensway along High Park (4) and Bayview Ave between
  Nesbitt Dr and Pottery Rd (12) have no addresses either, but no passage on them.

What this can't say:
- **How many of these deaths a fence would prevent.** Part of each stretch's events come
  from the intersections at its ends, and an animal killed at the corner is in the gap
  a fence must leave. The reports don't say which lay at the corner. Events named at
  places inside a stretch (a bridge, a trail passing under) lay along the road, not at a
  corner: 8 of Martin Grove's 37, 6 of Bathurst's 25.5, 28 of Bayview-at-Lawrence's 33.5.
  (Where two arterials cross on different levels, as Bayview and Lawrence do, such an
  event is shared between both, since the report doesn't say which road it was on.)
- **Driveways.** "Addresses" means the city's file gives the segment street numbers on
  either side; a segment with addresses may have few driveways or many, and one
  without may still have an entrance to a park.
- **Short stretches are favoured** by a rate per km. A stretch of 250 to 400 m is short
  for a fence by the research's standards; the busiest 25 are at most about 600 m long
  (the longest of the 283 ranked is 1.9 km).
  Several neighbouring stretches with a trail or a side street between them may be
  worth treating as one, with the gap handled (an underpass for the trail).
- **Cost and ownership**: none of it here. Roads and much ravine land are the City's;
  the conservation authority regulates the valleys (RESEARCH.md).
- Divided roads are counted as separate stretches per carriageway, with the events at
  their ends shared between them.

Open questions, updated:
- Look at the top stretches on the ground or on street-level imagery: fences, walls,
  guardrails already there, the bridge or culvert underneath (dry? passable?), paths
  worn by animals, driveways the file doesn't show.
- Put the stretches on the map, so they can be seen against the ravines.
- Which of the top stretches belong together (the two either side of Bayview on
  Steeles; the two along High Park on The Queensway)?
- Tell road deaths from other deaths. The calendar is one handle; a second could be
  where: address reports by postal area against the length of arterial road in it.
- Smaller culverts: does anyone publish them?
- The same records for other cities: ask them.

## 2026-12-22: what a fence would save, and whether anyone could tell

The ranking of stretches says where a fence could go. Before anyone pays for one, two more
questions need an answer: how many animals would it save there, and could we show that it
worked? `tools/pilot` answers both as far as the reports allow.

**What to expect if nothing is built.** The top of any ranking is part bad luck, and luck
doesn't last: a stretch with a run of bad years will usually look better afterwards, fence
or no fence. So each stretch's rate is pulled towards the average of all 283, the more so
the less road and time it rests on (empirical Bayes, the usual method in road safety).
Made from the early years only and held against the later ones, in events a year per km
of road, on the stretches with the highest rate in the early years:

| Learnt from | Held against | Stretches | Past rate | Forecast | Came |
|---|---|---|---|---|---|
| 2013-2019 | 2020-2025 | top 10 | 6.41 | 5.67 | 5.08 |
| 2013-2019 | 2020-2025 | top 25 | 5.25 | 4.68 | 4.48 |
| 2013-2022 | 2023-2025 | top 10 | 6.39 | 5.84 | 4.24 |
| 2013-2022 | 2023-2025 | top 25 | 5.08 | 4.68 | 4.19 |

- **The places stay bad, a little less so.** The top 25 of the early years kept 82 to 85%
  of their rate. The forecast sees much of that coming, but not all: it was a little too high
  each time, and for the top 10 of 2013-2022 by a lot.
- **Anyone who fences the worst places and compares before with after will see an
  improvement that isn't the fence's.** For the top 10 that was a fall of a fifth to a
  third, with nothing built.
- The forecast's range for five years ahead (9 in 10) held 91% of the time in the past for
  the 25 highest forecasts (a mild check: part of its width was measured on the same years).

**What a fence would save.** Fences cut deaths by 54% on average in the studies there are
(RESEARCH.md), none of which tested a roadside fence for raccoons, skunks or squirrels. If
one did as well here:

| | Stretch | Events a year, forecast | Saved a year, reported animals | Last 3 years, a year |
|---|---|---|---|---|
| 1 | Sheppard Ave E: Meadowvale Rd to Twyn Rivers Dr | 2.8 | up to 1.5 | 2.6 |
| 2 | The Queensway: Colborne Lodge Dr to Ellis Ave | 3.4 | up to 1.8 | 2.3 |
| 3 | Yonge St: York Mills Rd to William Carson Cres | 2.0 | up to 1.1 | 1.3 |
| 4 | Martin Grove Rd: Westhumber Blvd to Milkwood Ave | 2.7 | 0.3 to 1.4 | 2.5 |
| 7 | Bathurst St: Codsell Ave to Hinder Area Trl | 1.8 | 0.2 to 1.0 | 0.3 |
| 11 | Bayview Ave at the Lawrence Ave E ramps | 2.4 | 1.1 to 1.3 | 2.2 |

(Numbered by forecast; the full list is in `data/pilot.csv`.)

- **One or two reported animals a year, at best, for each fence.** The upper number counts every
  event of the stretch, the lower one only those named at a place inside it. Most
  reports name a corner, and a fence has to leave the corner open. For the best 25
  stretches together, only 14% of the events are known to have lain along the road; for
  the rest nobody can say from this data.
- **All 25 together: 9.7 km of road and 3 to 23 reported animals a year**, at most 1.1% of the
  2,186 events a year on arterial roads. The deaths are spread out. The 283
  ranked stretches have 8% of them, and all stretches of 250 m or more, near a ravine or
  not, about a quarter. The other three quarters are on shorter pieces
  between side streets, lanes and paths, too short for a fence.
- Reports are not deaths. Many animals surely die unreported, and some that are reported
  didn't die on the road. The data can't say how many of either, here or anywhere else.
- For the cost, RESEARCH.md has US$40 to over $100 per metre of fence. A stretch of 380 m
  fenced on both sides would be about US$30,000 to 76,000, before the costs of working
  on a city road, and then its upkeep.

**Could one tell that it worked?** We put imaginary fences on the past: on stretches
picked from the 25 highest forecasts of that time, taking away 54% of what came
afterwards, and asked whether the drop stood out from what stretches do by themselves
(more than in 95 of 100 trials with no fence). How often it did:

| Fences | After 1 year | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| 1 | 2% | 12% | 19% | 22% | 25% | 28% |
| 3 | 39% | 59% | 66% | 62% | 68% | 79% |
| 5 | 62% | 74% | 84% | 90% | 92% | 97% |
| 10 | 80% | 95% | 99% | 100% | 100% | 100% |

- **One fence can't be judged by 311 reports.** Even one that prevents 54% would show only
  a bit more than one time in four after six years.
- **Five at once could**, in about three years, if a fence prevents half of all the events of its
  stretch. If it prevents only a quarter, because half of them lie at the corners, even
  five fences would show about one time in three after six years, and ten fences 67% of the time.
- The reason is that places change by themselves, typically by about 30% over a few
  years, on top of chance. More years don't remove that; more places do.
- These are rough numbers. The trials overlap, and there are only three to eight starting
  years for each column.

**What follows, as we read it:**
1. **First find out where along these stretches the animals lie.** It's the largest
   unknown in all of this (0.3 or 1.4 a year on Martin Grove Rd), it costs next to
   nothing, and it decides whether a fence makes sense at all. A regular walk along a
   handful of stretches, noting the exact spot, would begin to answer it within a year.
   The city's crews have to find each animal to pick it up; whether the City keeps a more
   exact place than it publishes is worth asking.
2. **A single fence may well help the animals there, but it won't prove anything.** To
   convince a city, plan several at once, with similar stretches left alone for comparison and
   somebody counting along the road, not only 311 reports.
3. **Fences alone won't change the total much.** They suit a few long, open stretches.
   What would help on the other 98% is a question we haven't touched yet.

**A place that went quiet, and one that only seems to have.** Bathurst St between Codsell
Ave and the Hinder trail was among our most fenceable places on 2026-12-20. It had about 2.5
events a year up to 2022, then 1, 0 and 0. Whatever changed there, somebody should look
before anything is planned. Steeles Ave E at Leslie St has 43 reports from 2014 to 2019
and none since, which no animal explains: names change in the city's records. On the same street,
"East Don River Trl / Leslie St" goes from 48 reports to 0 while "Don River E Branch /
Leslie St" goes from 1 to 39. It is rare. Of the 133 pairs of streets with 20 or more reports
before 2020, these are the only two with none since. But it does mean that a stretch
that goes silent should be checked before it is believed.

What this can't say, beyond the above:
- The later years' city-wide number of reports is taken as known when the forecast is
  tested, so this is about how stretches compare, not how many reports the city gets.
- The six in the table are single stretches. Neighbours (Sheppard Ave E either side of Twyn
  Rivers Dr, The Queensway either side of Colborne Lodge Dr) may work better as one long fence.

Open questions, updated:
- Where along the stretch do the animals lie? (See above; the City may know.)
- ~~What reduces deaths on the roads that can't be fenced?~~ Read on 2026-12-22, see
  [RESEARCH.md](RESEARCH.md) and the next section.
- Look at the top stretches on the ground or on street-level imagery: fences, walls,
  guardrails already there, the bridge or culvert underneath, paths worn by animals.
- Names that changed in the city's records: find the pairs that took over from each other.
- Put the stretches on the map, so they can be seen against the ravines.
- Tell road deaths from other deaths. The calendar is one handle; a second could be
  where: address reports by postal area against the length of arterial road in it.
- The same records for other cities: ask them.

## 2026-12-22: a test Toronto has already run (the plan; the answer is in the next section)

The research on roads that can't be fenced ([RESEARCH.md](RESEARCH.md)) has no test of any
measure for raccoons or skunks on city streets. But Toronto lowered the speed limit on
many arterials from 60 to 50 km/h, starting at the end of 2019, and the City publishes
which stretches and when. **Did the reports of dead animals fall there, compared with
arterials whose limit didn't change?**

This plan was written before any result was looked at, so that the answer can't choose the
method. All we have looked at is the form of the by-law data (one record per stretch:
street, from and to, limit, dates of each change) and, in the sections above, the reports
as a whole.

1. **Roads.** Changed: arterial segments whose limit went from 60 to 50 km/h. Unchanged:
   segments of the same class whose limit stayed the same throughout. Anything unclear in
   the by-law data is left out, and we say how much that was.
2. **First, did the cars slow down?** From the City's own speed counts on those roads,
   before and after. If they hardly did, a change in deaths can't be put down to the
   limit.
3. **Then the animals.** Events per year, after against before, on changed roads, divided
   by the same on unchanged roads. The 95% interval comes from resampling whole streets,
   not single events. Major and minor arterials are also shown apart.
4. **The pandemic began about three months after the first signs changed.** The main
   comparison leaves out March 2020 to December 2021. The version that keeps them is shown
   beside it.
5. **Checks that must hold, or the result isn't believed.** From 2013 to 2019 both groups
   must move alike. And a pretended change at the start of 2017, using only the years
   before the real one, must show nothing.
6. **What could be seen at all.** How large a fall the data could detect is worked out
   from the years before 2019, before step 3.
7. **Whatever comes out is published**, including "no difference" and "can't tell".

What it can't settle: the roads weren't picked at random (the City made exceptions, for
example in industrial areas), and these are reports, not deaths.

Two other things the City did, looked at and put aside for now:
- **Speed humps.** The City's list has 1,235 places, but only 197 with a date. 71 of those
  are from 2025, too recent, and nearly all the others are from before our data starts.
  The City may have the missing dates.
- **Raccoon-resistant green bins**, handed out district by district from spring 2016 to
  late 2017 (news reports). Less food might mean fewer raccoons at the roadside. But a
  researcher who weighed dead raccoons before and after found them no lighter (news
  reports), so we expect little.

Open questions, updated:
- The test above.
- Where along the stretch do the animals lie? The City may know.

### The details, fixed the same day, still before any result

We have now worked through the by-law and the lists of speed counts, but not yet looked at
the animals on one group of roads against the other. What we found makes some choices
necessary. They are written down here, with the reasons, before the comparison is run.

What the by-law gives: about 277 km of arterial road (counting the two carriageways of a
divided road separately) went from 60 to 50 km/h between July 2019 and the end of 2021,
177 km of it by one by-law of July 2019. The City itself speaks of about 250 km of major
arterials in the first phase, so little seems to be missing. On about 540 km the limit
stayed the same from 2013 to 2025. About 45 km had gone from 60 to 50 in July 2016
already. The rest changed in other ways (mostly 50 to 40), or can't be read for certain
(31 km).

1. **The years.** Before: January 2013 to October 2019. After: January 2022 to December
   2025. November 2019 to December 2021 is left out, a little more than planned: the
   by-law is from July 2019, but the City says the signs went up in November and December,
   some roads followed in 2020 and 2021, and then came the pandemic.
2. **Which corner belongs to which group.** Reports name a corner. It counts as changed
   only if every arterial segment that meets there changed, and as unchanged only if every
   one kept its limit. Mixed corners are left out and counted; a second version shares
   them out.
3. **District by district.** More than half of the roads that changed are in Scarborough;
   the largest part of those that didn't is in Etobicoke and York. Raccoon numbers and
   outbreaks of disease differ from one part of the city to another. So the main
   comparison is made inside each of the City's four community council districts and then
   added up. (Downtown drops out: almost nothing there went from 60 to 50.) The plain
   version is shown beside it.
4. **A closer comparison.** About 100 km of arterials *stayed* at 60 km/h. They are the
   most like the changed ones, so they are also used alone as the unchanged group.
5. **A second, separate test.** The 45 km that changed in July 2016 are in neither group.
   They are compared with the same unchanged roads: January 2013 to June 2016 against
   January 2017 to October 2019. That is a small test, but one without a pandemic in it.
6. **The interval.** Whole streets are drawn again at random, with everything on them. A
   corner of two arterials goes with the one that has more corners in the comparison.
7. **The pretended change.** The same roads and method, 2013 to 2016 against January 2017
   to October 2019. If the 95% interval doesn't include 1, the two groups weren't moving
   alike before, and the main result isn't believed.
8. **Corners without a big road.** Where only small streets meet, the limit on the
   arterial nearby can't matter much. So the same comparison is made for those corners,
   each counted with the arterial nearest to it, if there is one within 500 m. If the
   small streets show the same change as the big ones, then it is the neighbourhood and
   not the limit.
9. **What could be seen.** The scatter between streets in the pretended change tells how
   large a fall we would find four times out of five, if it were there.
10. **When we would say it worked.** Only if the cars slowed down more on the changed roads
    than on the others, the main interval lies below 1, the pretended change shows nothing,
    and the small streets don't show the same. Anything else is "no difference seen" or
    "can't tell", with the size of effect that can't be ruled out.

The program is written, tested and reviewed with the main result hidden. Only then is it
shown.

What we expect, for the record: not much. Elsewhere, lower limits without anything else
have slowed cars by only a few km/h, and in our own numbers faster streets that are
equally busy didn't have more events.

## 2026-12-22: did 50 km/h instead of 60 save animals? We can't tell

This is the answer to the plan above. The plan, the program and its tests were finished
and public before the answer was looked at. By the rule set beforehand it is **"can't
tell"**: on the roads that went from 60 to 50 km/h the number of events ended up 12% lower
than on the roads that kept their limit (0.88 times; 95% interval 0.76 to 1.01). The
interval still includes 1, no difference, if only just. A fall of up to a quarter fits the
data, and so does none at all.

**First, did the cars slow down?** Yes, but not only there. The City has measured speeds
both before (2013 to October 2019) and after (since 2022) on 33 stretches that changed and
on 76 that didn't:

| | before | after | change |
|---|---|---|---|
| went from 60 to 50 | 57.6 km/h | 50.4 km/h | -7.2 |
| kept their limit | 50.7 km/h | 45.6 km/h | -5.0 |

So the lower limit seems to account for only about 2 km/h (0.2 to 4.3). Why cars got
slower everywhere we don't know: speed cameras, fuller roads, or how and where the City
counts. For our question it means that the two groups of roads differ less than the signs
suggest, and so there is less to see.

**Then the animals.** 1,405 corners on changed roads, 3,942 on unchanged ones, events
before (January 2013 to October 2019) and after (2022 to 2025). Below 1 means fewer on the
changed roads:

| comparison | ratio | 95% interval |
|---|---|---|
| **main: district by district** | **0.88** | **0.76 to 1.01** |
| without districts | 0.86 | 0.76 to 0.97 |
| against the roads that stayed at 60 only | 0.93 | 0.69 to 1.42 |
| major arterials only | 0.91 | 0.74 to 1.11 |
| minor arterials only | 1.06 | 0.82 to 1.34 |
| mixed corners too, shared out | 0.91 | 0.82 to 1.00 |
| changed in 2019 only, with the pandemic | 0.87 | 0.75 to 1.00 |
| second test: the roads changed in 2016 | 1.07 | 0.74 to 1.50 |

The checks held. The pretended change in 2017 shows nothing (0.99; 0.87 to 1.14), and the
small corners nearby didn't change with the big roads (1.06; 0.78 to 1.34), though they
are few and swing a lot. When whole streets were called "changed" at random, 200 times,
the main interval left out 1 in 2.5% of them, so it isn't too narrow.

**Why we don't call it a small success.** Most versions lean the same way, and one of them
leaves out 1. But that one wasn't the main one, and picking it now is exactly what the
plan was meant to prevent. There are also two reasons to expect that the true number is
nearer to 1:
- **The kind of road.** After seeing the answer we noticed that the main comparison didn't
  do what step 1 of the plan says: compare roads of the same class. The changed roads are
  mostly major arterials, and major and minor ones moved differently. With major held
  against major and minor against minor it is 0.93 (0.77 to 1.10). This version was added
  afterwards, so it counts as a remark, not as the result.
- **The second test**, the one without a pandemic in it, shows nothing. But it is small:
  it would have missed anything but a very large fall.

**What could have been seen.** A fall of about 18% or more would have shown four times out
of five. For 2 km/h that is a lot to ask. The test could rule out a miracle, and it did:
50 km/h signs didn't halve these deaths, or cut them by a third.

What this doesn't say: that slower cars don't help. The signs changed the speed too
little, compared with the other roads, to find that out. And as before: these are reports,
not deaths, and the City didn't choose the roads at random.

How it was made: `tools/limits` reads the limit of every stretch, day by day, out of 767
records of the by-law. In 5 of them one end couldn't be found, and 31 km of 1,148 km of
arterials stay unclear; those are left out. `tools/slower` makes the comparison.

Open questions, updated:
- The same test with more years. The interval will narrow slowly; it is worth running
  again in a few years.
- Places where cars were *really* slowed down (speed humps, narrower lanes). The City may
  have the dates that are missing from its list.
- Where along the stretch do the animals lie? The City may know.

## 2026-12-22: road deaths, or sick animals that died beside the road? (the plan)

Everything here rests on something we never tested: that an animal reported at a corner of
a big road was killed by a car. The data has no cause of death. Raccoons also die of
distemper, in waves, and some of those lie beside roads too. If that is most of them,
fences and slower cars would save far fewer animals than the counts suggest.

The city's files hold something we hadn't used: about 169,000 requests about *sick or
injured* wildlife since 2012. When distemper comes through, they should rise. The virus is
said to go round Toronto's raccoons every two to three years (CTV News, 2022-11-10). One
rise is going on now: 3,887 requests about unwell raccoons from September 1 to December 6,
2026, against 2,260 in the same weeks of 2025, though the city doesn't confirm that it is
distemper (CP24, 2026-12-09). So the idea is simple. **When a wave of sickness comes, do
deaths on big roads rise as much as deaths at addresses?** If they rise as much, the two
are the same kind of death. If they hardly rise, most deaths on big roads have another
cause.

What was already known when this was written: the yearly totals of sick and of dead
reports for the whole city (seen while listing the request types), and the calendar above,
where arterials have a smaller share of November and December. Nothing about how reports
of the dead follow reports of the sick, in any group.

**The numbers used**
- Sickness: requests about sick or injured wildlife *at addresses*, by area and month,
  2013 to 2025. Those at intersections are left out, since many of them will have been
  hit.
- Deaths: wildlife reports at addresses, and events at intersections of arterial roads,
  counted as in `tools/seasons`. Collector and local streets are shown as well.
- Areas: Etobicoke York, North York, Scarborough, Toronto and East York, by the ward in
  the report.
- 2026 is left out because the year isn't complete. It can serve as a fresh check later.

**The comparison.** For each group, how strongly deaths follow sickness (b): deaths are
modelled as Poisson counts, with a level for each area in each month of the year, a level
for each single month that all areas share, and sickness to the power b. The shared level
removes whatever happens to the whole city at once: weather, holidays, the pandemic, the
new request types in 2022. What is left is whether deaths rise *more* in the area where
sickness rises more. The answer is the ratio **r = b on arterials / b at addresses**.
Things that blur both alike, such as injured animals counted among the sick, cancel out in
r.

**How to read r.** If deaths on arterials were the same mix as at addresses, r would be 1.
If none of them had to do with the waves, 0. If all the deaths at addresses came from the
waves, the share on arterials would be r; if only some did, it would be less. So r is
roughly the most that sickness could account for.

**Steps, in this order**
1. Does the thermometer work? b at addresses must be clearly above 0. Dead *pets* are the
   check: they don't catch the raccoons' wave, so their b shouldn't be more than half of
   that at addresses. If it is, we are measuring how eagerly people report. If either
   fails, stop: can't tell.
2. Does the method raise false alarms? Pair the arterial events with the sickness of
   another year, many times. A 95% interval should miss 0 about 1 time in 20.
3. What could be seen? Make up arterial events with a known r and see what comes out. If a
   true r of 0 isn't put below 0.5 at least 4 times out of 5, use wards instead of the
   four areas, and if that doesn't help either, say that the data can't answer this.
4. Only then the arterials. The code is finished, tested, reviewed and published first.

**The verdict, fixed now**, from the 95% interval of r (whole years drawn again at
random):
- all of it below 0.5: at most half of the reported deaths on big roads belong to the
  waves of sickness;
- all of it above 0.5: a large part may, and the project has to say so at the top;
- otherwise: can't tell, and we report which values are ruled out.

**What could fool it.** Sick raccoons may be reported from quiet residential streets, and
big roads lie elsewhere in the same area. That alone would make r too low. Two checks:
wards instead of the four areas, which brings the two closer together, and intersections
of local streets, which are corners too but lie between the houses; if those also hardly
follow sickness, a low r on arterials says something about corners, not about cars. In the
other direction, more raccoons mean more sick ones and more on the road, which makes r too
high. And a sick raccoon wanders into traffic: it counts as part of the wave here,
although a car killed it. Deaths that have nothing to do with the waves *or* with cars,
such as old age, can't be seen this way at all.

### What the checks said, and one change to the plan (same day, still before the answer)

The tool is `tools/sickness`. Steps 1 to 3 were run with the answer hidden, 2013 to 2025:

- **The thermometer works.** Deaths at addresses follow sickness clearly (b = 0.28, 95%
  interval 0.24 to 0.33), dead pets don't (0.03; -0.11 to 0.15). The waves can be seen
  moving through the city: Etobicoke York had its highest year in 2023, North York and
  Toronto and East York in 2024.
- **False alarms are as they should be**, 5% by area and 6% by ward. At first they were
  9%: thirteen years are few to draw from, so the interval is now widened by the usual
  correction.
- **It couldn't quite see enough.** A true r of 0 was put below 0.5 in 61% of the made-up
  data sets by area and in 78% by ward. The plan asked for 80%. **So by the plan the
  answer is: these data can't tell.** 78 is close to 80, but a rule that bends when it is
  nearly met isn't one.

**The change.** More data is a better way to see more than a softer rule, and there is
some: 2026, left out above because the year isn't complete, has January to November, and a
large wave in the autumn. So the test is run once more, by ward, with 2013 to 2026. The
rule stays at 80%, and is now judged by 1,000 made-up data sets instead of 200, so that
luck plays a smaller part. The verdict stays as fixed above. If it still falls short, that
is the end of it until there are more years: no third version. The price is that 2026 can
no longer serve as a fresh check.

**A leak, to be open about.** An earlier version of step 3 gave every year the sickness of
a *different* year. One of the reviewers (Gemini) noticed that this lets the real answer
shine through a little, upside down: the table showed -0.03 where it should have shown 0,
which hints at an r of very roughly 0.4, give or take 0.3. That is fixed, and none of the
rules was changed because of it. But we did see that hint before writing this change.

## 2026-12-22: road deaths, or sick animals? Sickness plays a part

**The verdict, by the rule fixed beforehand: a large part of the deaths reported at
corners of big roads may belong to the waves of sickness.** When sickness rises in a ward,
deaths on its big roads rise too, 0.71 times as strongly as deaths at addresses do (95%
interval 0.52 to 0.90). We had hoped for a number near 0. It isn't.

With the wards and the years 2013 to 2026, all checks were passed before we looked: deaths
at addresses follow sickness (b = 0.24, 0.18 to 0.29), pets much less (0.07), false alarms
came in 2% of 200 tries, and a true r of 0 would have been put below 0.5 in 98.9% of
1,000.

| compared with deaths at addresses (1 = follows sickness as much) | r | 95% interval |
|---|---|---|
| **main: corners of big roads, by ward** | **0.71** | **0.52 to 0.90** |
| major arterials only | 0.71 | 0.47 to 0.96 |
| collector streets | 0.86 | 0.49 to 1.29 |
| local streets | 0.86 | 0.51 to 1.29 |
| expressways | 0.72 | -0.03 to 1.46 |
| pets at addresses | 0.29 | 0.03 to 0.65 |
| big roads, by area | 0.68 | 0.46 to 0.87 |
| big roads, slow drifts in each ward taken out | 0.66 | 0.45 to 0.88 |
| big roads, without cancelled requests | 0.71 | 0.53 to 0.90 |
| big roads, sickness of this month and the last | 0.71 | 0.51 to 0.89 |

Every version lands between 0.66 and 0.71. The lower end is close to 0.5, and in three
versions a little below it, so "above a half" is a narrow pass; "not 0" is not. Corners of
local streets seem to follow sickness nearly as much as addresses do, which speaks against
the idea that big roads follow it less only because they are corners; but their interval
is wide.

**How much is it, then?** This part was added after seeing the answer, so it counts as a
remark. r only says how big roads compare with addresses, and deaths at addresses don't
follow sickness very closely either. Where the sick reports double, deaths at addresses go
up by about 24% and those on big roads by about 17% (with the counting noise in the sick
reports taken out; 18% and 12% as counted). Suppose that sick reports grow in step with
the number of sick animals, and that deaths answer to them in the same way in every month.
Then sickness would be behind roughly b of the deaths: **about a quarter on big roads, and
a third at addresses.** With its interval, the first is anything between a tenth and a
third, and neither assumption is certain. If a wave makes people call more often about
each sick animal, or if there is a season when sickness kills many but hardly changes from
year to year, the true share is larger; if part of the link comes from something else (see
below), it is smaller. So a quarter is a rough guess and not a limit. If every animal
found dead in a garden had been sick, it would be around 0.7.

**What it doesn't say.**
- Not that these animals weren't hit. A sick raccoon wanders into traffic, in daylight,
  without fear. In theory every one of them could have been killed by a car, some of them
  because they were sick. Expressways, where one would expect hardly anything but cars to
  kill, follow sickness about as much (0.72), though so uncertainly that it proves
  nothing.
- Not that sickness itself is behind all of the link. Where there are more raccoons, there
  are more sick ones and more on the road, even if none of those was sick. That makes r
  larger. And people who call about one thing call about another: dead pets still follow a
  little (0.29), although cats don't get distemper and dogs are usually vaccinated. That
  can push r either way.

**What it changes.**
- We should no longer write "road deaths" for what are reports of dead animals near a
  road.
- What a fence could save (`tools/pilot`) was already little, and it may be less than
  that: a fence doesn't cure anyone. Those numbers assumed that every animal had been hit.
- The places on the shortlist stay: nearly all had an event in every single year, with a
  wave or without. But whether sickness strikes more at certain corners, close to where
  many raccoons live, this test can't say, and whoever goes to look should keep it in
  mind.
- In a year with a wave, more deaths on a road say little about the road. Any
  before-and-after comparison, a fence, a lower limit, needs a comparison group from the
  same wards.

**What is still open.** How many of the animals picked up from big roads were sick is a
question for somebody who examines them. We found no study that did. The City picks them
up; a hundred of them, looked at by a wildlife lab in a year with a wave, would settle
more than this file ever can.

How it was made: `tools/extract` now also collects the requests about sick or injured
animals, and `tools/sickness` makes the comparison. The plan, its one change and the
finished program were public before the answer was known (three commits of the same day).
Two other AI models reviewed it in three rounds before that and found real mistakes, among
them the leak described above. The part "how much is it" came afterwards; in a fourth
round they toned down several sentences of this text that claimed too much.

## 2026-12-23: which places next, and why those? (the plan)

**Corrected the same evening, before anything was fitted.** The plan said that events are
counted "as everywhere here", with reports seven days apart or more. Everywhere else here it is
**three** days, and the quick look had really used seven. It had also counted 383 places
that have only one street name in the City's file. No report can name such a place, so
their zeros mean nothing. From here on it is three days and 19,337 places. The quick look
done again that way:

| Forecast | as first written | corrected |
|---|---|---|
| road class | 43% | 42% |
| road class, and a ravine within 100 m or not | 45% | 43% |
| the place's own past, pulled towards the average of its road class | 82% | 79% |
| the same, for a single year ahead | 83 to 86% | 75 to 82% |

The questions, the five wards, the predictors and the limits for the verdict stay as they were.
The text below is the plan as it was first written.

Two questions that sound alike and need different tools:
- **A. Where will animals be reported in 2027?** For that, a place's own past is allowed.
- **B. What makes a place bad?** For that it isn't: a model that knows the past only has to
  say "here again". It should have to work it out from the surroundings.

Events are counted as everywhere here (reports of dead wildlife at an intersection, seven
days apart or more), at the 19,720 places where two streets of known class meet.

**What we already know, and it matters.** This plan was written after a quick look at how
well simple forecasts do, with a throwaway script that nobody reviewed. It covered years
seen many times before. The events of 2022 to 2025 were predicted from 2013 to 2020, and
scored by how much of the *explainable* difference between places each forecast gets: 0%
if all places are taken as alike, 100% if only chance is left (estimated by simulation).

| Forecast | explainable part |
|---|---|
| road class | 43% |
| road class, and a ravine within 100 m or not | 45% |
| the place's own past, pulled towards the average of its road class | 82% |

For a single year ahead (2023, 2024, 2025) the last one reached 83 to 86%, and knowing the
ravine added nothing to it. So a place's past already holds most of what there is to know,
and there is little left for a clever model to add. Between 45 and 82 there is a lot of
room, and that is question B. No other predictor has been looked at for it. The findings
above on traffic, speed, pedestrians and bridges were known.

### A. The forecast for 2027

The dull one, from the third line of the table. It will be published here with its numbers
before the end of January 2027, before the City's file has any report from 2027 in it.
It is scored once 2027 is complete, by the explainable part as above and by how many of
the year's events fall on the 100 places it ranks highest. It has to beat the plain past
average. How many reports the whole city gets in 2027 is not part of the forecast.

### B. The model of the surroundings

**The test.** Learn from the events of 2013 to 2020, predict those of 2022 to 2025 (2021
lacks two months). And learn in some wards, predict in others: a neighbouring corner has
nearly the same trees and the same streets, so with places picked at random the neighbours would
give the answer away. Places within 300 m of a ward that is being predicted are left out of
the learning.

**Five wards are put away**: 1, 3, 4, 15 and 21, drawn by `random.Random(2027)`. Everything
is chosen and tuned on the other twenty, each predicted from the other nineteen. The five are
opened once, at the end, with the finished and reviewed program.

**The predictors**, in five groups, chosen for a reason and not because they fit:

| Group | What | Why |
|---|---|---|
| 1. Road | road class, number of streets meeting, ravine within 100 m | the starting line |
| 2. Cars | vehicles a day, measured speed, speed limit | what hits them |
| 3. Shelter | share of land under trees and in green spaces within 250 m, distance to water and to the ravine, bridge or culvert nearby | where they live and walk |
| 4. Food | litter bins within 250 m, share of detached houses, kind of zoning, garbage put out by day or by night | what they come for |
| 5. People | other 311 requests at the same intersection in 2013 to 2020 (potholes, signs, litter; nothing about animals), pedestrians, population density, and from the census: age, income, renters, language, share born abroad | who sees them, and who calls |

Weather is not among them. It is nearly the same all over the city on any day, so it can't
say where. It belongs to the question *when*, which comes later.

**About group 5.** It is there to correct for reporting, and that is all it can do. Someone
who has just moved here may not know that 311 exists. A place where nobody calls looks
safe in this data, and isn't. So:
- The group is judged and published as a whole. We don't rank its parts, and we don't write that
  a kind of resident goes with dead animals. The data couldn't show that: the census
  figures are averages for whole neighbourhoods, and these are reports.
- If the group matters, the map of "bad places" has been partly a map of who calls, and
  the project has to say so at the top.

**The models.** First a Poisson regression that anyone can read. Then one that can find
bends and combinations by itself (boosted trees). The second is used only if it gets at
least 2 points more on the twenty wards.

**Does a group help?** Each is added to the road group alone, and taken away from the full
model, because the groups overlap (trees grow along ravines). It counts as helping if it
adds at least 1 point in both, with the 95% interval above 0 (wards drawn again at random).
If only the first holds: it stands in for something else we have.

**The verdict, fixed now**, from the five wards put away:
- 65% or more: the surroundings explain most of it, and it makes sense to look for bad
  places where nobody has reported any;
- 50 to 65%: they add something to road class, but the past remains the better guide;
- below 50%: what we can measure about the surroundings tells us hardly more than the
  size of the road.

**Afterwards, the odd ones.** Which places have far more events than their surroundings
suggest, or far fewer? The first may have a hole in a fence or somebody feeding raccoons.
The second may have something that works. Both are worth a visit, and neither is a
finding until somebody has looked.

**What it can't say.** What would happen if anything were changed. A predictor that works can
be a stand-in for the real cause. Trees, bins and houses are as they are today, or in 2019,
not as they were in each year. And everything counted here is a report, not a
death.

## 2026-12-23: what lies around each intersection (measured, not yet compared)

`tools/surroundings` has measured the predictors of the plan above for all 19,337
intersections. Nothing in it has been compared with the reports of dead animals yet, and they
have no part in the measuring. What came up on the way and matters for the model:

- **Woods, not trees.** The City's file draws woods and groups of trees, 47 square kilometres
  in all, and no single trees in streets or yards. In the middle case 3% of the land within
  250 m is wooded. So the model will know about woods, not about old maples in back yards.
- **Six thousand requests at one corner.** King and John seemed to have ten times as many 311
  requests as any other place. They were complaints and compliments about City staff, filed at the
  City's own offices there. Whatever 311 handles itself is now left out.
- **Much of the traffic isn't known.** Vehicles a day are counted at 63% of the intersections,
  speed at 44%, pedestrians at 30%, and the speed limit has been worked out for arterials only.
  Decided now, before any result: a gap gets the middle value of its road class, and the
  model is told that it was a gap.
- **Garbage at night is rare.** Only 376 intersections, nearly all downtown, lie where household
  garbage is collected by night. Whatever the model says about it will rest on little.
- **A broken counter.** On one residential street 85% of the drivers supposedly keep to 144 km/h or
  less. Speeds over 100 now count as not known.

Two checks against something independent. For some 77,000 requests from 2019 and 2020 the City
gives the ward itself: it was ours in 94% of them, the ward next door in 6% (corners on a
boundary), and never any other. And the shares of woods and green land around 40 random
places came out within 2 percentage points of counting 4,000 random points in each circle.

## 2026-12-23: the model is built, and hasn't been asked yet

`tools/explain` carries out part B of the plan. This was written, reviewed and published before
it was run on the real events. What the plan left open is settled like this:

- **The number of trees and the strength of the regression's brake** are the best of four each
  on the twenty wards. Nothing else is tuned.
- **"Only chance is left"** is now calculated exactly instead of simulated. It assumes, as in the
  first look, that a place's own past pulled towards its road class is its true rate. New: where
  two carriageways share an event, it counts half at each, and halves scatter less. The first
  look ignored that. It makes all points about 1 lower, so the test gets slightly stricter.
- **A second count of cars.** The plan names vehicles a day. The City also counts vehicles an hour at
  the intersections themselves, at some places without a daily count. It is in the group "cars" too.
- **Closeness.** Distances count from 1 at the thing itself down to 0 at 500 m. Vehicles, bins, requests,
  density and income count by their logarithm: from 1 to 2 is as much as from 10 to 20.
- **The five wards are locked away by the program itself.** Their events are replaced by "not a
  number" as soon as they are read, unless the tool is run with `--open`.
- **The first outside library.** The tool needs numpy. The boosted trees are our own, about 40
  lines, so nothing else was needed.

**Does the method work?** It was tried on invented cities: the real intersections with their
real surroundings, but with made-up events, so that the truth is known. Places there also
differ for reasons that nobody measured, one by one and by neighbourhood. In how many of 16
cities each group was said to help, first with strong effects (about one and a half times the events
for one step up), then with effects half as strong (about a quarter more):

| What is true in the city | cars | shelter | food | people |
|---|---|---|---|---|
| only the road matters | 0, 0 | 0, 0 | 0, 0 | 0, 0 |
| more cars count | **16, 0** | 0, 0 | 0, 0 | 0, 0 |
| woods and parks count | 0, 0 | **16, 16** | 0, 0 | 0, 0 |
| litter bins count | 0, 0 | 0, 0 | **16, 10** | 0, 0 |
| it counts who calls | 0, 0 | 0, 0 | 0, 0 | **16, 12** |

The trees were used in all 8 cities where only woods and bins *together* made a difference, and in
none of 8 where each counted on its own. The right two groups were found in those 16 cities
with one miss, and no other group was accused.

So, decided before seeing the answer, this is how to read it:
- **"It helps" can be believed.** In 176 cities no group was accused wrongly.
- **"No" isn't proof of nothing.** A weaker effect can be missed, and one of cars nearly always will be:
  the size of the road already says most of what a count of cars could add.

**Don't expect 100 points.** Even in these cities the model reached only 55 to 63, although
it knew everything with an effect that can be measured. The rest is what makes single places
different for reasons nobody measured. How much of that there is in the real city nobody
knows; in the invented ones it was our choice. The limits of 50 and 65 in the plan stay as they are.

## 2026-12-23: what makes a place bad? The answer

> **Corrected on 2026-12-26.** The doubt below about the ravines was unfounded: with other requests held equal the 1.5 stands. We had
> read one of six columns as if it were the whole ravine. See the last section of that date.

> **Corrected on 2026-12-26.** Land outside the city had been taken for empty. Measured rightly, all the surroundings get 78.9 in the five wards
> instead of 78.8, and 77.5 in the twenty instead of 77.4. No verdict changes. See the section "a mistake at the edge of the city. The answer".

Run once the method was public (commit 344553e), first for the twenty wards, then, with nothing changed,
for the five put away.

**Verdict, by the rule fixed before: 78.8 points in the five wards. The surroundings explain most of it.**

| Forecast of the events 2022 to 2025 | twenty wards | the five wards |
|---|---|---|
| size of the road | 40.5 (33.5 to 45.9) | 40.8 |
| everything about the road | 55.4 (47.8 to 61.3) | 55.5 |
| all the surroundings | 77.4 (71.4 to 83.0) | **78.8** |
| for comparison: the place's own past | 75.4 (68.6 to 81.5) | 79.6 |

So a program that is told nothing about what was ever reported at a place predicts it about as well as the
place's own past does. The trees got 77.9 on the twenty, less than 2 points more, so the plain regression was used.

**What helps** (twenty wards, in points):

| Group | added to the road | taken from the full model | by our rule |
|---|---|---|---|
| cars | +7.5 (3.7 to 11.5) | +0.9 (0.0 to 1.8) | stands in for something else |
| shelter | +0.9 (0.2 to 1.7) | +0.2 (-0.2 to 0.6) | no |
| food | +2.4 (0.3 to 4.9) | +2.5 (1.4 to 3.8) | helps |
| **people** | **+18.4 (14.7 to 22.8)** | **+13.0 (11.1 to 15.0)** | **helps** |

> **Corrected on 2026-12-26.** What the next sentence says is mostly wrong. Where more is reported, people don't call much more readily: more lies there. The numbers of the model stand. See
> "how many eyes does a street have? (the answer)" at the end.

**The map of bad places is partly a map of who calls.** The group that was only there to correct for
reporting adds more than all the others together: other 311 requests, pedestrians, density and the census, taken as one.
Which of them does it wasn't tested, on purpose (since split in two: see 2026-12-24 below). The plan said that the project then has to say so at the
top, and now it does. How large that part is, this can't tell: where many people are and many call, there is
usually more traffic too, and it was counted at only 63% of the places. So the group may also stand in for cars.
Without it the model gets about 64 points.

**Woods, parks, water and bridges say almost nothing more** once road, traffic and people are known. In the
invented cities the method found such an effect in 47 of 48, even at half strength in all 16. So if there
is one, it is small. Whether an animal lives nearby may matter less than we thought for where it is *reported*. It
also puts a question mark over an earlier finding here: near a ravine, places of the same road class have 1.5 times
the events. In this model a ravine within 100 m goes with only 1.09 times. The two can't be compared directly (the
model holds much more equal, spreads the effect over several columns, and pulls all effects
towards none), so the 1.5 stands for now, but it has to be checked.

**"Food" helps, but it isn't about litter bins.** More bins don't go with more events (0.98 times for one step).
The largest number in the group is for garbage collected by day, 1.66 times. Only 376 places have collection by
night, nearly all downtown. So it may simply say that downtown has fewer reports than its big, busy streets
suggest. We don't conclude anything about food from it.

**Cars** help until people are in the model, then hardly any more. That fits what was written down before: a
modest effect of cars is one this method misses. It isn't evidence that cars don't matter.

**A check made after the first answer, before opening the five wards.** Could a dead animal also be filed as
something else, such as road cleaning, so that the answer hides in the count of other requests? Then they would fall on
the same days at the same corner. They hardly do: about 200 of 199,000 more than chance.

**What else to keep in mind.** The strongest of the four brakes won, so an even stronger one might have been a
little better; we left it, as planned. The five wards are used up: any later version needs a new test,
and the best one is 2027. And as before: reports, not deaths, and no causes.

**Next**
- The odd ones: places with far more or far fewer events than their surroundings suggest.
- A map that asks what would be reported if people called equally everywhere. Only that could point to bad
  places which nobody reports.
- The ravines again, with the number of other requests held equal.
- For 2027, a second forecast beside the plain one: a place's past pulled towards what its surroundings suggest instead of
  the average of its road class. Both get published before the end of January and scored alike.

## 2026-12-24: is it how many people, or who they are? (the method)

The answer above raised the question at once: what exactly about people was it? The plan said that the
group is judged only as a whole. We change that rule here in one respect, together, and **after** seeing the first
answer. So this is a second look at the same twenty wards and not a new test: the five are used up.

`tools/explain --people` splits the group into two halves:
- **numbers:** other 311 requests at the intersection, pedestrians, people per square kilometre;
- **background:** what the census says about the whole neighbourhood: age, income, renters, language, share born
  abroad.

Each half is added to everything but people, and taken from the full model. It helps, as before, if both
make at least 1 point with a 95% interval above 0. The model stays the same.

**What stays forbidden.** No single fact is ranked or named, not even its direction. The tool doesn't print it.

**Can the method tell the halves apart?** In how many of 16 invented cities each half was said to help, with
strong effects, then with effects half as strong:

| What is true in the city | numbers | background |
|---|---|---|
| only the road matters | 0, 0 | 0, 0 |
| the numbers matter | **16, 15** | 0, 0 |
| the background matters | 0, 0 | **16, 12** |
| both matter | **16, 14** | **16, 13** |

**How to read it, decided before seeing it:**
- *Only the numbers help:* the correction needs to know how much goes on at a corner, not who lives around it.
- *Only the background helps, or both do:* reports differ between neighbourhoods in a way that goes with the census.
  That is **not** a statement about residents. The same figures also go with where a neighbourhood
  lies, how old it is, how its streets are built and how well the City's services are known there. It would be a reason to
  ask where reports are missing.
- *"No"* means small or nothing, not nothing: a weak effect was missed in up to 4 of 16 cities.

## 2026-12-24: is it how many people, or who they are? The answer

> **Corrected on 2026-12-26.** Land outside the city had been taken for empty. Some of these numbers move by 0.1 or 0.2 points, and no verdict changes.
> See the section "a mistake at the edge of the city. The answer".

Run once the method was public (commit ec26048). Twenty wards, points:

| Forecast | points |
|---|---|
| everything but people | 64.4 (58.4 to 69.8) |
| with the numbers | **77.5 (71.3 to 83.1)** |
| with the background | 64.6 (58.7 to 70.0) |
| with both | 77.4 (71.4 to 83.0) |

| Half | added to the rest | taken from the full model | by our rule |
|---|---|---|---|
| numbers | +13.1 (11.4 to 14.9) | +12.7 (10.9 to 14.7) | **helps** |
| background | +0.3 (-0.7 to 1.3) | -0.1 (-0.7 to 0.5) | no |

**It is how much goes on at a corner, not who lives around it.** All of what the group gave comes from the numbers:
other 311 requests, pedestrians and density. The census background of the neighbourhood adds nothing we can
see, not even when the numbers aren't known. In the invented cities the method found an effect of the background in all 32
cities where it was strong, and in 25 of 32 where it was half as strong. So a large one is unlikely.

What follows from it: a map corrected for who calls has to take out how much goes on at a corner, and doesn't
need to know anything about its residents.

What it doesn't show:
- **A weak effect** could have been missed.
- The census gives averages for 158 neighbourhoods. Differences *within* a neighbourhood can't be seen.
- The share of detached houses also comes from the census. It was in the group "food" from the start, together with
  the zoning, and may have taken over a little of what the background could say.
- These are reports that name an intersection, about a quarter of all. For animals reported at an address
  it may be different.
- It is a second look at the same twenty wards, decided after the first answer.

## 2026-12-26: a review that was missing, and the numbers stand

The README says that two other AI models review every change before it is kept. For `tools/surroundings` and
`tools/explain` one of the two had run out of quota, and the answers above were published after a single
review. The second one has now been made. It found no way for the answer to leak into the model and nothing wrong
with the scoring. It did find three small flaws, now fixed:
- An area reaching far outside the city could have lost its outline and kept its holes, which would then have counted
  as land. No area in the City's files does, and from now on the tools stop with an error if one ever should.
  `tools/ravines` and `tools/stretches` had the same flaw.
- One useless draw among the 2,000 behind an interval would have cost the whole interval. There was none.
- A damaged zip file could have filled the computer's memory.

Everything was computed again afterwards: the measurements are the same to the last digit, and so is every number
for the twenty wards.

## 2026-12-26: three forecasts for 2027, and one of them knows the trees (the plan)

Written before any of the three has been computed, for 2027 or for an earlier year. Part A of the plan of 2026-12-23
promised one forecast, and the answer to part B asked for a second. This adds a third and settles the details.

**What is forecast.** For each of the 19,337 intersections, how many events 2027 will have compared with the
others. An event is what it was before: reports of dead wildlife, those less than three days apart counted once. How many
there will be in the whole city isn't part of it. That depends on sickness, on the weather and on how the City files
its requests.

**The three.** Each starts from a place's own events from 2013 to 2026 and pulls them towards what one would expect
there, the more so the less the past can be told from chance. They differ only in what they expect:

| | The past is pulled towards |
|---|---|
| 1. plain | the average of its road class |
| 2. surroundings | what the model of 2026-12-23 expects there, going by what lies around the place |
| 3. trees | the same model, told about single trees as well |

The model stays as it is: the regression, all five groups, the brake that won (1000). For each ward it learns from
the other twenty-four, without the places within 300 m of it, so that no place's own past gets in twice.
How strongly to pull is worked out for each road class, in the same way for all three.

**Why trees.** The owner's suggestion, and it fills a gap: until now the model knew woods, but no tree in a street or a
yard. The City has two files. One lists the 663,411 trees it looks after, with kind and trunk. The other has the
position and height of 1.25 million trees picked out from the air, about 59% of them without a public owner, so yards
are probably in it. Four numbers, each within 250 m of the intersection and each by its logarithm:

| | What is counted | Why |
|---|---|---|
| trees | trees seen from the air | cover, and a way up |
| tall trees | those of 20 m or more | old trees, public or private |
| thick trees | City trees with a trunk of 60 cm or more | hollows to sleep in. In a US study raccoons' den trees averaged 78 cm, all trees 50 |
| food trees | City oaks, beeches, hickories, walnuts, butternuts, cherries, plums, peaches, apples, mulberries and serviceberries | the US Forest Service's review of the raccoon names nearly all of them, and "berries of all kinds" |

Trunks over 250 cm (63 of them, one of a kilometre) are typing errors and count as not known. What we know about the
files already: the one from the air is dated 2021 and surely lacks many trees, and some City trees are entered
at an address or all at one point (up to 455). Trees and events have not been compared yet.

We don't expect much from them. Woods and parks added next to nothing, and there is little room left above
what a place's past says.

**The rule, for when 2027 is over.** Scored by the explainable part, as before, on all twenty-five wards:
- The plain forecast has to beat the bare average of each place's past.
- The second is better than the first, and the third better than the second, if it gets at least 1 point more
  with a 95% interval above 0 (wards drawn again at random). Worse is judged the same way. Anything between
  is "one year can't tell", and that isn't "no difference".
- Beside it, without a verdict: how many of the year's events fall on the 100 places each one ranks highest.
- If months are missing from the City's file, the others are scored. With fewer than 1,000 events there is no verdict.

**Can one year tell at all?** To be worked out before the forecasts are published, and published with them, whatever it says:
in made-up years in which one forecast is exactly right, how often does the rule notice, and how often does it see a
difference that isn't there? The rule doesn't change afterwards.

**A look back, as a hint only.** The same three, made for 2023, 2024, 2025 and 2026 from the years before each. These
years have been looked at many times, and the strength of the model's brake was chosen on some of them, so this
proves nothing. All three forecasts for 2027 get published even if the look back speaks against one.

**When.** The City renews its file about once a month, so December 2026 should be in it in early January, and the first
reports from 2027 about a month later. The forecasts are published in between, with a number for every
intersection, before the end of January. If December is still missing on January 25, they are made without it.

**What they can't say.** Why a place is bad, or what would help there. And as everywhere here: reports, not deaths.

Sources: raccoon, [Fire Effects Information System, US Forest Service](https://research.fs.usda.gov/feis/species-reviews/prlo);
den trees, [Smith and Endres 2012](https://research.fs.usda.gov/treesearch/41965) (we have read only a summary of it).

## 2026-12-26: the forecasts have their tool, and the trees are counted

`tools/surroundings` now counts the trees, and `tools/forecast` carries out the plan above. This was written before the look
back was run. So far only its trial has been started, with four made-up years to see that it works.

**The trees.** In the middle case an intersection has 405 single trees within 250 m that can be told apart from the
air, 19 of them 20 m or taller. The City looks after 16 with a thick trunk there, and 40 that bear food. Counted again in another way at 40
random intersections, no number was off by more than 2. Everything measured before is unchanged, and so is
the answer of `tools/explain` for the twenty wards.

**What the plan left open:**
- **The bare past** is a place's number of events so far, plus 0.05. Without that, a single event at a place that never had
  one would make the bare average infinitely wrong, and it would lose for a silly reason.
- **"Only chance is left"** takes the plain forecast for the true rates, as before. Where carriageways share events, how
  much of an event each one gets is taken from all the years, because it depends on the map and not on the year.
- **A forecast is made once.** The tool refuses to write it again, or once the City's file has a report
  from 2027, or before January 25 if December is missing.
- **2027 is over** when the file reaches into its last days, or into 2028.

Both reviewers found the same mistake before this was published: the scoring would have worked out from 2027 alone how carriageways
share events. It is fixed, and there is a test for it.

## 2026-12-26: can one year tell, and a look back

Both were run once the tool was public (commit 64ea39e). The forecasts for 2027 themselves come in January.

**Can one year tell the forecasts apart?** In 200 made-up years for each line, each with about 2,372 events, one of the three
was exactly right:

| What is exactly right | surroundings against plain | trees against surroundings |
|---|---|---|
| plain | worse in 100% (-5.4 points on average) | can't tell in 100% (0.0) |
| surroundings | better in 100% (+5.5) | can't tell in 100% (-0.1) |
| trees | better in 100% (+5.5) | can't tell in 100% (+0.1) |

- **2027 can decide between the first two.** In these years the rule never got it wrong. The real year will be less
  tidy, because places also change for reasons that no forecast knows.
- **It can't decide about the trees, and we know that now.** Told about the trees, the model expects almost the same as before.
  Even if the third forecast were exactly right, it would be only a tenth of a point ahead, and the rule asks for a whole one.

**The look back.** Points for each year, forecast from the years before it:

| | 2023 | 2024 | 2025 | 2026, to November |
|---|---|---|---|---|
| bare past | 60.1 | 58.0 | 52.2 | 62.1 |
| plain | 78.7 | 76.0 | 72.4 | 80.7 |
| surroundings | **84.4** | **81.5** | **78.0** | **86.1** |
| trees | 84.4 | 81.6 | 78.1 | 86.1 |
| surroundings against plain | +5.7 (3.9 to 7.7) | +5.5 (3.3 to 8.0) | +5.6 (3.5 to 8.0) | +5.4 (3.4 to 7.6) |
| trees against surroundings | +0.0 (-0.2 to 0.3) | +0.1 (-0.1 to 0.3) | +0.0 (-0.2 to 0.3) | +0.1 (-0.1 to 0.3) |

- **The surroundings add something to the past**, about five and a half points in every one of the four years. On 2026-12-23 the first look said
  that there is little left for a clever model to add. There was a bit more than we thought. It is a hint: these
  years have been looked at many times, and the brake was chosen on some of them. 2027 is the test.
- **It doesn't help to name the worst places.** On their 100 highest places all of them, even the bare past, catch between 7% and 10% of the year's
  events, now one a little ahead, now another. At a place with many events the past speaks for itself. The surroundings help
  where there have been few.
- **The trees add nothing to a forecast.** That doesn't mean trees don't matter to the animals. If they make a place worse, they have done
  so for years, and it is in the place's past already. The question whether they explain anything where the past is hidden, as in
  part B, hasn't been asked. The five wards for a fair answer are used up.

As the plan says, all three get published in January, the third as well.

## 2026-12-26: do the ravines still matter where people call equally often? (the plan)

Written before anything in it has been computed.

**The question.** On 2026-12-18 we found that intersections within 100 m of a ravine area have 1.52 times the events of
others of the same road class. On 2026-12-23 it turned out that the number of *other* 311 requests at a corner says more
about reported animals than anything else we have. That number wasn't held equal in the ravine comparison. If corners near
ravines are simply busier, the 1.52 is partly or wholly about that.

**What we know already.** In the model of 2026-12-23 a ravine within 100 m went with only 1.09 times the events, but that number
is pulled towards none and spread over several columns. So we expect less than 1.52. The places and the years are the ones the
1.52 came from, and they have been looked at many times. This is a correction of an old number, not a fresh test, and there can't be a
fresh one: 2027 will have new events, but at the same corners. For this plan we have only looked at what the
other requests are about, in the whole city.

**The comparison.** The same as before, with one more thing held equal:
- The 19,337 intersections of the later work, events from 2013 to November 2026, near = within 100 m of a ravine area.
- The intersections of each road class are cut into ten bands by their number of other requests (2013 to 2020). Equal numbers stay together.
- Inside each band, near is compared with far. The bands are put together as before: the events seen near ravines, over those there would be
  if each place had the average of the far places in its own band.
- The 95% interval comes from drawing whole wards again, 2,000 times. The old one drew single intersections, as if
  neighbours had nothing to do with each other, and was probably too narrow. The 1.52 gets a new one as well.

**The verdict.** Half of the old effect is 1.23 (1.23 times 1.23 is 1.52).

| Times the events near a ravine, equally busy | Verdict |
|---|---|
| interval above 1, and 1.23 or more | it stands, with the new number |
| interval above 1, but less than 1.23 | there is something, but most of it was how busy the corners are |
| interval includes 1 and ends below 1.23 | it was how busy the corners are |
| interval includes 1 and reaches 1.23 | we can't tell |
| interval below 1 | the other way round: fewer near ravines |

**What else could be behind it.** Each of these gets a number and an interval too:

| | What is held equal | Why |
|---|---|---|
| a | requests and vehicles a day (three bands in each of the ten), where cars were counted | few roads cross a valley, so those that do carry more cars |
| b | requests and the length of road a corner speaks for (three bands in each of the ten) | near a valley the corners are further apart. If people name the nearest one, it collects the animals of a longer piece of road |
| c | only requests a valley can't cause: signals, signs, markings, pot holes, snow and ice, none of them on bridges or expressways | fallen trees, dumping and flooding may come *from* the ravine. Holding those equal would take out part of what we are looking for |
| d | requests, vehicles and length together (five, three and three bands) | all at once, but in small groups |

The length is that of the corner's main street, the streets of its own road class, as far as they are nearer to it than to any other
of the intersections, measured along the street. For *a* and *d* the comparison with requests alone is made again at the same
places, so that a change of places isn't taken for an effect of cars.

"It stands" goes into the README without an addition only if *a* to *d* all get the same verdict by the table. Otherwise the README says
which of them changes it.

Also shown, without a verdict: each road class by itself (the 1.7 on major arterials and the 0.84 on local streets need new
numbers as well), and the steps of distance, each against 500 m or more.

**First on invented cities.** The method is tried where the truth is known: real corners and real ravines, made-up
requests and events, with a ravine effect of 1, 1.23 and 1.52. The requests are made up as well because a count
of them is only a rough measure of how busy a corner is, and what it misses could be mistaken for the ravine. If the method
sees more than 1.05 on average where the truth is 1, it gets improved before it is used on the real events, and that will be written here.

**What hangs on it.** The shortlist and the stretches for a fence only looked at roads close to a ravine. The places on them have the
events they have, whatever comes out. But if a ravine makes no difference to equally busy corners, there are places just as bad elsewhere that
those lists never looked at.

**What it can't say.** Whether ravines matter to the animals. They live there, whoever calls. And as everywhere here: reports, not deaths.

## 2026-12-26: the ravine recheck has its tool, and hasn't been asked yet

`tools/recheck` carries out the plan above. This was written, reviewed and published before it was run on the real events.

**One change to the plan, before any answer.** Where reports only follow the length of road and ravines do nothing, comparison *b* still saw
1.07 times the events near them: three bands of length are too coarse, because a few corners speak for more than a kilometre. It
now has six, and so has *d*. That leaves 1.04.

**What the invented cities say.** The average of 100 cities of each kind: how many times the events near a ravine each comparison sees.

| What is true there | a ravine really means | same road class | and requests | and vehicles (a) | and length (b) | all (d) |
|---|---|---|---|---|---|---|
| reports follow the requests | 1 | 1.04 | **1.00** | 1.00 | 0.99 | 0.99 |
| | 1.52 | 1.59 | **1.54** | 1.53 | 1.51 | 1.51 |
| they follow them half | 1 | 1.00 | **1.00** | 1.00 | 0.99 | 0.99 |
| | 1.52 | 1.54 | **1.52** | 1.52 | 1.51 | 1.52 |
| the length of road counts too | 1 | 1.30 | **1.26** | 1.21 | 1.04 | 1.04 |
| | 1.52 | 1.97 | **1.92** | 1.84 | 1.57 | 1.58 |
| vehicles count too | 1 | 1.02 | **1.01** | 1.00 | 0.99 | 0.99 |
| | 1.52 | 1.55 | **1.54** | 1.52 | 1.50 | 1.51 |

- **The method can be believed.** With requests held equal it sees nothing where there is nothing, and 1.52 where that is the truth. Where the truth
  was 1 and reports followed how busy a corner is, it said "it stands" in none of 200 cities. In 17 of them it was sure of a small effect one
  way or the other that wasn't there. Where the truth was 1.52 it always said "it stands".
- **At exactly 1.23 it is a coin toss** between "it stands" and "something". That is what a limit is.
- **Requests can't be behind much of it, and we know that now.** Corners near ravines hardly get more other requests than corners of the same
  road class elsewhere. Even if reports followed the requests one to one, that would make 1.04 out of nothing, not 1.52.
- **The length of road could be.** On major arterials a corner near a ravine speaks for 169 m of its main street in the middle case, further away for 114.
  If twice the road meant twice the reports, that alone would look like 1.30, and holding requests equal wouldn't notice: it said "it stands" in 61
  of 100 such cities. So the answer to look at closely is *b*, not only the verdict.

**How rough a measure requests are.** Between even and odd years they differ by 1.3 to 1.9 times as much as chance would do. The invented cities have
that roughness in them.

Both reviewers found that a draw with events only near ravines was thrown away instead of counted as infinite, as the other tools do. There is none in
data like ours, and it is fixed. One of them noticed that the numbers would have changed with every new month in the City's file. The plan
says November 2026, and now the tool does too.

## 2026-12-26: do the ravines still matter where people call equally often? The answer

Run once the method was public (commit b01cd53).

**It stands.** Of two equally busy corners on the same kind of road, the one near a ravine has on average one and a half times the events.

| Held equal | Times the events near a ravine | 95% interval | Verdict |
|---|---|---|---|
| road class, as before | 1.51 | 1.38 to 1.65 | |
| **road class and other requests** | **1.50** | **1.35 to 1.68** | **it stands** |
| a: requests and vehicles a day | 1.51 | 1.35 to 1.67 | it stands |
| b: requests and length of road | 1.39 | 1.28 to 1.50 | it stands |
| c: only requests a valley can't cause | 1.51 | 1.38 to 1.66 | it stands |
| d: requests, vehicles and length | 1.41 | 1.31 to 1.53 | it stands |

(1.51 and not 1.52, because expressways and lanes are no longer in it. The requests alone gave 1.50 or 1.51 at the places of *a*, *b* and *d* too.)

- **We expected less, and were wrong.** How busy a corner is matters a lot for its reports, but corners near ravines aren't busier than others.
  So it can't be what makes the difference.
- **About a fifth of it is the road.** Corners near a ravine speak for a longer piece of it. With that held equal, 1.4 is left. We hadn't
  thought of this before the plan, and the verdict alone would have missed it.
- **The closer, the more.** With requests held equal, against 500 m or more: 1.92 inside a ravine area, 1.81 within 50 m, 1.42 at 50 to 100 m, 1.33 at
  100 to 250 m, 1.20 at 250 to 500 m.

| Road class | as before | other requests held equal |
|---|---|---|
| Major arterial | 1.72 (1.50 to 1.97) | 1.68 (1.45 to 1.96) |
| Minor arterial | 1.53 (1.28 to 1.87) | 1.55 (1.29 to 1.90) |
| Collector | 1.34 (1.12 to 1.58) | 1.26 (1.09 to 1.42) |
| Local | 0.84 (0.72 to 0.97) | 0.90 (0.81 to 1.00) |

The bigger the road, the more a ravine beside it matters. On local streets it doesn't, or there are slightly fewer.

**Then why did the model say 1.09?** Looked at after the answer was known. The model has six columns that all describe a ravine: whether there is one within
100 m, how close it is, woods, green land, water, bridges. The 1.09 was the first of them alone. All six together make 1.35 between near and
far, and the whole model expects 1.57 where there were 1.58 (twenty wards, 2013 to 2020). So the model never disagreed. We had read one column
as if it were the ravine. We had also blamed the brake, wrongly: with a hundredth of it the first column says 1.08.

And that taking away the whole group "shelter" cost the model only 0.2 points isn't a contradiction. The column for the ravine within 100 m stayed in the
model, in the group "road". Also, a fifth of the places having half as many again is a lot for the animals there, and little for a score that is mostly about
the difference between big roads and small ones.

**What follows.** The shortlist and the stretches for a fence looked beside ravines, and that was a good place to look.

**What it doesn't show**
- Whether people near ravines call more about *animals* than others who call equally often about pot holes. No number here can tell. If they did,
  one would expect more events on local streets near ravines as well, and there aren't.
- Why there are more: more animals living there, more of them crossing, or fewer other ways across the valley.
- As everywhere here: reports, not deaths.

The number was computed a second time in a different way, with other code and other groups of like corners, and came out at 1.51.

**Next:** the odd places, those with far more or far fewer events than one would expect.

## 2026-12-26: the odd places (the plan)

Written before the expected and the real number have been compared at any single corner.

**The question.** At which corners are far more dead animals reported than one would expect there, and at which far fewer? Where there are more,
something may be going on that no map shows: a gap in a hedge, a den, a drain, food left out. That is worth a visit. Where there are fewer,
either something works, or nobody reports. Both would be good to know.

**What is expected.** The model of 2026-12-23 with all its groups and the same brake, plus one new thing: the length of road a corner speaks for, which turned out
to matter in the section above. It learns from the events of 2013 to November 2026. For each ward it learns from the other twenty-four,
without the places within 300 m of it, so no corner has a say in what is expected of it. Then each ward is brought to its own
total. If all of a ward reports more, that is a question about the ward and not about a corner.

**When a corner is odd.** Corners differ more than chance allows, for reasons nobody measured. How much more is worked out for each road class, and a
corner's number is pulled towards what is expected accordingly, as in the forecasts. After that:

| | far more | far fewer |
|---|---|---|
| we are 95% sure that its true rate is | at least 1.5 times what is expected | at most half of it |
| together with all corners within 250 m it has | at least 1.25 times what is expected | at most 0.8 times |
| from 2022 to 2026 alone it has | more than expected | fewer than expected |

The second line is there because people name one corner and not the one beside it. The third, because a place that has been put right, or got a
new name, isn't worth a visit.

**The list.** At most 25 of each kind. They are ranked by how many events a year there are above what is expected, or below it, after the pull, because that is the number of
animals. A corner within 250 m of one already on the list goes with that one.

**Is it more than chance?** The worst of 19,337 corners look bad in any case. So the choice is made once from the odd years alone and checked in the even
ones, and the other way round, with everything learned again from the years used for choosing (and without the third line, which needs both).
In the years that had no part in choosing them
- the corners with far more must have at least 1.5 times what is expected, with a 95% interval above 1 (wards drawn again);
- those with far fewer at most two thirds, with an interval below 1.

If one of the two fails, that list isn't published as a list of odd places, and we say so. We expect both to hold: a place's own past is known to add
something to its surroundings.

**First on invented cities.** Once with nothing but chance: how many corners get on the list by mistake? And once with 40 corners on arterial roads that really have three times
what is expected, and 40 that have a fifth of it: how many of them are found?

**What it can't say.** Why a corner is odd: the list is a list of questions. A single person who reports every animal at one corner looks exactly like a bad corner.
A corner that isn't on it can be just as bad, if a big road beside a ravine makes that the expected thing: those are on the shortlist. And
as everywhere here: reports, not deaths.

## 2026-12-26: the odd places have their tool, and nobody has looked yet

`tools/odd` carries out the plan above. This was written, reviewed and published before any corner was looked at.

**Does it work?** On average of 20 invented cities of each kind:

| What is true there | | far more | far fewer |
|---|---|---|---|
| nothing but chance | on the list | 0 | 0 |
| corners differ as they do here, 40 on arterial roads have 3 times and 40 a fifth of what is expected | on the list | 25 | 8.9 |
| | wrongly on it | 0.2 | 0.3 |
| | of the 40, counted as odd | 9.8 | 0.8 |
| | the same, where at least 8 events were expected | 5.8 of 6.8 | 0.8 of 5.4 |
| | the check says that the list holds | in all of them | in 45% |

- **Chance alone puts nobody on a list,** and a place that is on one nearly always belongs there.
- **Far more is found where there is enough to go by.** At a corner where two events would be normal in 14 years, six don't prove anything.
- **Far fewer is hard to be sure of.** Two instead of ten can still be luck. So that list will be short, and if the check fails for it, that doesn't mean that
  there are no such places.

Both reviewers found the same mistake: how sure we are was worked out with an approximation that is wrong where hardly anything is expected. It could have
put quiet corners on the list of far fewer. It is exact now. One of them noticed that a report on New Year's Eve and one on January 1 could tie
the two halves of the check together; that never happened in these 14 years.

## 2026-12-26: the odd places. The answer

> **Corrected the same day.** Land outside the city had been taken for empty, so too little was expected of corners at its edge. Two places here
> don't belong on the list: **Bayview Ave / Steeles Ave E** (10) and **Eglinton Ave W / Centennial Park Blvd** (24). Finch Ave E / Leslie St and
> Steeles Ave / Yonge St take their places, and 92 corners count as odd. See the section "a mistake at the edge of the city. The answer".

Run once the method was public (commit cfa9ff1).

> **Added on 2026-12-27.** 15 of the 25 places on the present list also stay on it when every event is left out in which the City cancelled all reports. Which ones: see "what are the cancelled first reports? (the answer)" at the end.

**Far more: it holds.** Corners chosen from half of the years had **2.49 times** (2.14 to 2.83) what is expected in the other half, which had no part in
choosing them. 91 of the 19,337 corners count as odd. These are the 25 places with the most events above what is expected:

| | Where | Events since 2013 | expected | since 2022 | expected | Metres to a ravine area |
|---|---|---|---|---|---|---|
| 1 | Neilson Rd / Sheppard Ave E | 80 | 29 | 19 | 9 | 500 or more |
| 2 | Kingston Rd / Port Union Rd / Sheppard Ave E | 64 | 21 | 14 | 7 | 279 |
| 3 | Ellesmere Rd / Neilson Rd | 58 | 16 | 20 | 5 | 175 |
| 4 | Dundas St W / Royal York Rd | 54 | 12 | 14 | 4 | 271 |
| 5 | Bayview Ave / Moore Ave | 61 | 25 | 21 | 7 | 165 |
| 6 | Sheppard Ave E / Meadowvale Rd | 54 | 16 | 18 | 5 | 202 |
| 7 | Don Mills Rd / Eglinton Ave E | 58 | 23 | 22 | 7 | 209 |
| 8 | York Mills Rd / Wilson Ave / Yonge St | 64 | 32 | 15 | 10 | 10 |
| 9 | Park Rd / Rosedale Valley Rd | 61 | 30 | 19 | 10 | 0 |
| 10 | Bayview Ave / Steeles Ave E | 54 | 23 | 24 | 8 | 13 |
| 11 | Ellesmere Rd / Morningside Ave | 55 | 26 | 12 | 8 | 13 |
| 12 | St Clair Ave E / Warden Ave | 52 | 25 | 12 | 7 | 17 |
| 13 | Dufferin St / Steeles Ave W | 44 | 15 | 13 | 5 | 206 |
| 14 | Bathurst St / Sheppard Ave W | 51 | 25 | 10 | 8 | 128 |
| 15 | York Mills Rd / Banbury Rd / Chipstead Rd | 41 | 11 | 11 | 3 | 500 or more |
| 16 | Martin Grove Rd / Mercury Rd / Westhumber Blvd | 42 | 15 | 13 | 5 | 21 |
| 17 | Sheppard Ave E / Twyn Rivers Dr | 45 | 19 | 12 | 6 | 23 |
| 18 | Bathurst St / Codsell Ave | 39 | 11 | 6 | 4 | 3 |
| 19 | Lawrence Ave E / Scarborough Golf Club Rd | 38 | 12 | 10 | 4 | 500 or more |
| 20 | Bayview Ave / Post Rd | 42 | 19 | 15 | 6 | 98 |
| 21 | Martin Grove Rd / Porterfield Rd | 39 | 16 | 19 | 5 | 395 |
| 22 | Mount Pleasant Rd / Roxborough Dr | 37 | 16 | 13 | 5 | 0 |
| 23 | Eglinton Ave E / Pharmacy Ave | 35 | 13 | 15 | 4 | 396 |
| 24 | Eglinton Ave W / Centennial Park Blvd | 32 | 10 | 7 | 3 | 23 |
| 25 | Crescent Town Rd / Dawes Rd | 34 | 13 | 10 | 4 | 0 |

"Expected" already takes in the size and length of the road, the traffic, a ravine nearby and how much people call there. So as far as the model can tell, none of these explains why a place is
on this list. 13 of the 25 aren't on the shortlist of 2026-12-17, which only looked within 100 m of a ravine area.

**Far fewer: no list.** Only two corners could be chosen from half of the years. They had next to nothing in the other half as well, but two are too few to judge by, so by our
rule there is no list. The invented cities had warned us that this could happen. It doesn't mean that there are no such places.

**Where a visit could start.** Our choice, made after seeing the list: places that are still far above what is expected since 2022, and two on one road.
- **Martin Grove Rd, from Porterfield Rd to Mercury Rd / Westhumber Blvd.** Both corners are on the list, 450 m apart: 81 events where 31 are expected, and 32
  against 9 since 2022. The stretch for a fence that was ranked third on 2026-12-20 begins at the second of them.
- **Sheppard Ave E, from Twyn Rivers Dr to Meadowvale Rd.** Also both, 380 m apart: 99 against 35, and 30 against 11 since 2022.
- **Ellesmere Rd / Neilson Rd.** Four times what is expected since 2022.
- ~~**Bayview Ave / Steeles Ave E.** A bridge or large culvert is 45 m away. Do animals use it, and if not, why not?~~ (No longer on the list, see above. The
  question about the bridge is still a good one, and with 54 events the corner is still among the busiest.)

What to look for, from the sidewalk and by day: a gap in a fence or hedge where a path comes out, tracks or droppings, a drain or culvert, garbage or food left out,
places where a wall or a barrier leaves an animal on the road, and where along the road it would come out. A photo and the exact spot are worth more than any number here.

**Looked at after the answer was known**, to see whether something ordinary is behind it:
- Counted again with other code: the same number of events at all 25.
- None of them comes from one bad year or one time of day. All have had events in at least 10 of the 14 years.
- The model isn't wrong about long roads or busy corners in general. Corners with 600 m of road or more have 1.06 times what is expected, those where 15 events or more are
  expected 1.05 times.
- 311 names only two of the streets at a corner. "Banbury / Chipstead" is on York Mills Rd, and two ramps turned out to be Dundas St W / Royal York Rd. The tool now
  gives the City's full names. No number changed.

**What it doesn't show**
- Why. That is what a visit is for.
- Whether one person near there reports every animal. The data has no names of callers, and that is as it should be.
- That these are the worst places. They are the most surprising ones. The busiest are on the shortlist.
- As everywhere here: reports, not deaths.

## 2026-12-26: the odd places and the fence stretches are on the map

The map now shows the 25 odd places (a diamond) and the 25 busiest stretches where a fence could run (a line), next to the ravines. Each can be switched
off, and each has its table on the page. The numbers are the ones above and those of 2026-12-20; nothing was worked out anew.

> **Corrected the same day.** With the right list it is six of the 25 stretches, all of them among the first seven. The three others ended at Bayview Ave / Steeles Ave E.

Seen side by side, the two lists meet: **nine of the 25 stretches touch an odd place, among them six of the first seven.** The stretch ranked first,
Sheppard Ave E from Meadowvale Rd to Twyn Rivers Dr, lies exactly between two of them.

That is less of a coincidence than it looks, so it is no second proof. A stretch is given part of the events at the corners where it ends, so a corner with far more events
than expected also lifts the stretch beside it. It does say where a fence and a visit would be about the same animals.

Also put right: names such as McCowan Rd were written "Mccowan".

## 2026-12-26: a mistake at the edge of the city (what gets corrected)

**The mistake.** `tools/surroundings` measures how much of the circle of 250 m around a corner is woods, green land, houses or shops, and counts the litter
bins and the trees in it. At the edge of the city a part of that circle lies in Vaughan, Markham, Mississauga or Pickering. The City's files say nothing about
that part, and the tool took it for land with nothing on it. On Steeles Ave that is half of the circle. So the model thought that these corners have
less around them than they do, and expected too little of them.

**How it was found.** By asking, after the odd places were published, whether they bunch up anywhere. Three of the 25 lie exactly on the city limit. So this isn't written
before the answer: a rough calculation has already been made, with other code. In it the corners with more than a fifth of their circle outside the city had 1.36 times
what `tools/odd` expects of them, and the others 0.99. With shares of the part inside the city it was 1.13, and two places dropped off the list:
Bayview Ave / Steeles Ave E and Eglinton Ave W / Centennial Park Blvd.

**The correction.** What can be seen of a circle is the part in one of the City's wards or on water. The City's file has all of Lake Ontario, and nothing stands on a lake,
so a corner by the shore stays as it was. Shares are now shares of the part that can be seen, and counts are brought up to a whole circle. That changes
431 of the 19,337 intersections, and no number at any other.

**What it can't correct.** Distances. A ravine, a creek or a bridge just outside the city isn't in the files either. At the edge there may be one closer than we think.
How much is left will be shown: `tools/odd` now says how the corners at the edge do as a whole.

Both reviewers found the same mistake in the first version of this correction: whether a tree or a bin lies in the city was decided by its square of 10 m and not by the exact line. It is
exact now.

**What happens now, fixed before the corrected tools are run on the events:**
- No rule, limit or setting changes. Whatever the list of odd places is afterwards replaces the one above and the one on the map. The old one stays readable here, marked.
- Everything that rests on these measurements is computed again: the model of 2026-12-23 for the twenty and the five wards, the two halves of the people group, the ravine recheck, the
  look back of the forecasts. The five wards are used up, so that isn't a new test, only the same numbers without the mistake.
- The three forecasts for 2027 haven't been made yet. They will use the corrected measurements. Nothing else in their plan changes.

## 2026-12-26: a mistake at the edge of the city. The answer

Run once the correction was public (commit ae9c49d).

**The mistake was real, and small for everything but the list of odd places.** 138 corners have more than a fifth of their circle outside the city. They now have
**1.13 times** what is expected (0.89 to 1.37), and that can be chance. The rest have 1.00.

**The odd places.**
- **Two leave the list.** Bayview Ave / Steeles Ave E has 54 events where 28 are expected and not 23. Eglinton Ave W / Centennial Park Blvd has 32 where 14 or 15 are expected and not 10. Both
  still have about twice what is expected, but we can no longer be 95% sure that it is really 1.5 times or more.
- **Two are new:**

| | Where | Events since 2013 | expected | since 2022 | expected | Metres to a ravine area |
|---|---|---|---|---|---|---|
| 11 | Finch Ave E / Leslie St | 58 | 29 | 16 | 10 | 457 |
| 25 | Steeles Ave / Yonge St | 31 | 11 | 10 | 4 | 500 or more |

- **The other 23 stay,** each within one rank of where it was. What is expected of them changed by 1.2 events at most.
- The check in the years that had no part in choosing says the same as before: 2.49 times (2.12 to 2.84). 92 corners count as odd. For far fewer not a single corner could be chosen now, so there is still
  no list.
- 15 of the 25 aren't on the shortlist of 2026-12-17.
- **Two of the 25 lie on the city limit,** Dufferin St / Steeles Ave W and Steeles Ave / Yonge St. We tried, after the answer, what happens if the 1.13 is counted as normal for big roads at the edge: both still count as
  odd, though the second falls just below the first 25.
- For a first visit three suggestions are left: Martin Grove Rd, Sheppard Ave E at Twyn Rivers Dr, and Ellesmere Rd / Neilson Rd.

**Everything else that was computed again:**

| | before | now |
|---|---|---|
| the model of 2026-12-23, five wards | 78.8 | 78.9 |
| the same, twenty wards | 77.4 (71.4 to 83.0) | 77.5 (71.5 to 83.0) |
| food added to the road | +2.4 (0.3 to 4.9) | +2.2 (0.0 to 4.8) |
| food taken from the full model | +2.5 (1.4 to 3.8) | +2.7 (1.5 to 4.1) |
| numbers, added to the rest and taken from the full model | +13.1 and +12.7 | the same |
| background, the same way | +0.3 and -0.1 | the same |
| forecasts looked back at: surroundings against plain, 2023 to 2026 | +5.7, +5.5, +5.6, +5.4 | +5.7, +5.5, +5.6, +5.5 |
| the ravine recheck | 1.50 | the same, to the last digit |

- No verdict changes. The one that comes closest is food: it still counts as helping, but the interval of the first number now only just stays above 0.
- In the made-up years for 2027 the rule tells the forecasts apart as often as before.
- The trial of the odd places on invented cities was repeated. For far more it says the same. For far fewer the check holds in 5 of 20 cities, where it was 9 before. With 20 cities that is
  no clear difference, and it says once more how hard that list is to be sure of.
- The trials of 2026-12-23 and 2026-12-24 weren't repeated. They are about the method, and that hasn't changed.

**What we take from it.** The odd places were checked in years that had no part in choosing them, and the mistake got through. It had to: it was the same every year. Such a check finds
luck. It doesn't find something that is always measured wrongly.

## 2026-12-26: how many eyes does a street have? (the plan)

Written before anything in it has been computed for any place or kind of place.

**The question.** The map is partly a map of who calls. The number of other 311 requests at a corner says more about reported animals than anything else we have, and we can't tell
why: because more people there report what they see, or because more goes on there, for animals too. As long as we can't, a quiet street with few reports may be safe, or
it may be a street where nobody looks. And the biggest finding here, that the size of the road matters most, could partly mean that more people pass by on big roads.

**The idea.** When an animal has just been reported, everybody knows one thing about that corner: it is lying there. How soon does a *second* person report it? Where many people look and call, soon. Where
few do, hardly ever, because the City picks it up first. So the second report measures the eyes of a street, and the number of animals has nothing to do with it. That is what
we were missing: something that depends on the callers and not on the animals.

**What we have looked at,** to see whether it can be done: only the whole city together. Of 39,921 first reports at intersections 1,908 were followed by another one within 12 hours. In the first three hours there are
about 0.8 for every 100 animals and hour, after a day 0.1, and in the second week 0.015. So nearly all of the early ones are about the same animal.

**How it is measured.**
- The 19,337 intersections of the later work, reports from 2013 to November 2026. A *first report* is one with no other at that corner in the 14 days before.
- A *second report* is the next one there, more than 5 minutes and at most 12 hours later. Within 5 minutes it is more likely one person who has pressed the button twice.
- Nobody calls at four in the morning. So the 12 hours are counted by the share of a day's reports that comes in at those hours in the whole city.
- A new animal can turn up in the same 12 hours. How many of those to expect follows from the corner's own number of events, and they are subtracted.
- The result is the *calling rate*: how many reports a day an animal would get that lies there and isn't picked up.

**Test 1: other requests.** A regression inside the road classes says how steeply the calling rate rises with the number of other requests, and another one how steeply the events do. If requests only stand for
callers, the calling rate has to rise at least as steeply as the events. If they stand for something else, it doesn't rise.

**Test 2: the size of the road.** The same for major arterials against local streets: how many times the calling rate, how many times the events.

**The verdict, the same for both.** Steepness is compared in logarithms, and the 95% intervals come from drawing whole wards again, 2,000 times.

| The calling rate rises | Verdict |
|---|---|
| interval above 0, and at least half as steeply as the events | much of it could be who calls |
| interval above 0, but less than half as steeply | a part of it is who calls, most of it isn't |
| interval includes 0 and ends below half | it isn't who calls |
| anything else | we can't tell |

"Could be", because the calling rate says how much *at most* is due to callers. Where nearly every animal gets reported anyway, twice the eyes don't find twice as many.

**How many does nobody report?** That follows from the calling rate and from how long an animal lies there if nobody calls, before something eats it, the snow plough takes it or nothing is left. We don't know how long, so
there will be three answers, for 1, 3 and 7 days, for the whole city and for each road class. No verdict: it is a range, and probably on the low side, because an animal has to be reported once to be
counted here at all, and those lie where people look.

**What could spoil it, and what we do about it.**

| | |
|---|---|
| The City picks up faster on big roads, so there is less time for a second report | everything again with 6 hours instead of 12, and with 24 |
| 311 may tell a caller that it knows already, and write nothing down | if it does so everywhere alike, the level is too low, but the comparisons hold. The level is called a lower bound |
| The way of reporting changed in 2022 | 2013 to 2021 and 2022 to 2026 each by themselves |
| Two animals at one spot (a mother with her young) are reported twice by one person | nothing. It can't be told apart |

If one of these changes a verdict, the README says so in the same sentence as the verdict.

**First on invented cities,** with the real corners and made-up animals, callers and pick-ups: once the requests stand only for callers, once only for animals, once for both by half, and the same for the size of the road. The method is used
only if the right verdict comes out in at least 80 of 100 cities where it is one or the other. If it doesn't, that gets published, and the answer stays unknown.

**What hangs on it.** If it works, the map can get a second view: not where animals are reported, but where they probably lie, with the streets where hardly anyone looks. That would be
the first list of places that no report could have led us to. If it doesn't, we know that this data can't say it, and that somebody would have to walk those streets and count. The three forecasts for 2027 stay as they
are: they are about reports.

**What it can't say.** Why an animal died, or which kind it was. And how many were taken away by someone who never called.

### Later the same day: one more check, and the method tried out

Still before anything has been computed for any place.

**One more check.** It comes from asking what can keep somebody from reporting an animal who would always do it: a road where nobody can stop, or not being able to check right away where it was. So where it is hard to
stop, a report may come later or not at all, or name the next corner somebody recognises. A second report would then be one corner further on, and we would miss it, on big roads more often than on small ones.
So everything is also done with second reports that name another corner up to 250 m away. How many new animals to expect there is counted at those corners too. If that changes a verdict, the same rule as for the others applies.

**The tool** is `tools/eyes`. What the plan had left open: both regressions are Poisson regressions on the road class and the logarithm of 1 + other requests. November and December 2021 are missing in the City's files, so a first
report counts only if the 14 days before it and the hours after it are covered. A report that can mean two corners (two carriageways) is followed as one place and then shared between them.
Whether new animals are counted rightly is checked in the second week after a first report, when hardly anything is left of the first animal.

**On invented cities it works.** 100 of each kind, with about as many second reports as in the real one:

| What is true there | Other requests | Major arterials against local streets |
|---|---|---|
| they only mean more callers | "much of it could be who calls" in 100 of 100 | 100 of 100 |
| they only mean more animals | "it isn't who calls" in 97 | 95 |
| half and half | "much of it could be" in 100 | 100 |
| only more animals, and big roads are cleared twice as fast | "it isn't who calls" in 95 | 100 |

The plan asked for 80. So the method is used. Two things to remember when reading the answer: "much of it could be" is also what comes out where only half of it is who calls, and in the invented cities a caller is
never told that the City knows already.

The number of animals nobody reports can be checked there too. In the invented cities an animal lies for three days on average, and between 71% and 93% of them are never reported. The tool finds 76% to 96%: always too many, by 2 to 5 points in the
whole city and by up to 7 on major arterials. The reason is that some of the animals are picked up within the 12 hours, and we count those hours as if they were still there. So as far as that goes, the answer is an upper bound. That only animals somebody has seen are
counted at all pulls the other way.

Two reviews of the tool found mistakes, and they were corrected before the answer: the years before and after 2022 were compared with the events of all years, the check in the second week mixed two groups of first reports, and where there are no
usable second reports at all the tool would have made up a number instead of saying "can't tell".

## 2026-12-26: how many eyes does a street have? (the answer)

Run once the tool was public (commit 5a186ff).

**On big roads more is reported because more lies there, not because more people call.** On major arterials there are 12.6 times as many events per intersection as on local streets. But once an animal
lies there, the next report comes only 1.2 times as readily.

| How steeply it rises (logarithm) | The calling rate | The events | Verdict |
|---|---|---|---|
| with other 311 requests | +0.08 (+0.02 to +0.14) | +0.70 (+0.65 to +0.75) | a part of it is who calls, most of it isn't |
| from local streets to major arterials | +0.17 (-0.01 to +0.34) | +2.54 (+2.27 to +2.80) | it isn't who calls |

There were 1,529 second reports within 12 hours, and 37 of them were to be expected from new animals.

**The same in other ways.** The two mildest verdicts change places, depending on how it is counted. "Much of it could be who calls" never comes out.

| | Other requests | Big roads |
|---|---|---|
| within 6 hours | +0.11, a part | +0.21, a part |
| within 24 hours | +0.07, a part | +0.16, it isn't |
| 2013 to 2021 | +0.05, it isn't | +0.15, it isn't |
| 2022 to 2026 | +0.13, a part | +0.23, it isn't |
| a corner within 250 m counts as well | -0.11, it isn't | +0.18, a part |

So the rule from the plan applies: hardly anything or a small part, we can't tell which, but not much.

**What follows from it.**
- The size of the road stands as the most important thing we know, and now on firmer ground.
- Other 311 requests helped the model more than anything else about people. We had taken that as a sign that the map partly shows who calls. For the most part it doesn't. Where many requests come from, more goes on, and that seems to
  bring animals and cars together too. What exactly, we don't know.
- A quiet street with few reports is most likely one with few dead animals, and not one where nobody looks. We found no size of road and no number of requests at which people hardly call. We haven't looked
  at anything else, such as single neighbourhoods.
- The second view of the map that the plan had hoped for would look much like the first. We aren't making one.

**How many nobody reports: perhaps most, but this is the weakest number here.** If an animal lies for so long when nobody calls:

| | 1 day | 3 days | 7 days |
|---|---|---|---|
| everywhere | 92% | 79% | 62% |
| major arterials | 92% | 78% | 61% |
| minor arterials | 91% | 78% | 60% |
| collectors | 93% | 83% | 67% |
| local streets | 93% | 81% | 65% |

It assumes that 311 writes down every call. If it wrote down only one in five of the second ones, about 40% would go unreported on major arterials (at 3 days), not 78%. On the other side, animals that are hard to see are hardly in it.

### After the answer: three attempts to break it

None of this was planned, and none of it is in the tool.

**1. Are these really second reports of the same animal?** The City's own files say so, in a column we hadn't used for this: whether a request was cancelled.

| Cancelled | First reports | Second reports |
|---|---|---|
| major arterials | 28% | 83% |
| minor arterials | 32% | 86% |
| collectors | 28% | 82% |
| local streets | 29% | 88% |

So most second calls are written down and then cancelled, because the City knows already, and about as often on big roads as on small ones. That was the biggest doubt left: had 311 left out second calls
mostly on big roads, it would have looked just like this answer. Calls that were never written down can't be seen here either.

**2. Animals aren't all equally easy to see.** In the invented cities they were. If only the most visible ones get reported on quiet streets, a second report comes soon there too, and a difference between callers
could hide. We worked that out for 146 cases, with visibility from equal to extremely unequal, 1 to 30 days on the road, and 311 writing down from all to one in twenty of the second calls. If half of the difference
between the roads came from callers, the calling rate would rise by at least +0.75. If all of it did, by at least +1.61. We measured +0.17, at most +0.34. In the worst of these cases that would still leave room for about a quarter of the difference.

**3. New animals are counted too low.** In the second week after a first report 810 corners got their next one, and 438 were to be expected: reports come in waves, and we had assumed they don't. For the answer it makes no
difference. With 1.85 times as many new animals the verdicts stay, and with 4 times as many it is "it isn't who calls" for both.

**What it can't say.** It is about reports that name an intersection. Three out of four give only a postal code, and at a front door it may be different. And it doesn't say why the animals died.

## 2026-12-27: what are the cancelled first reports? (the plan)

Written before anything in it has been computed.

**The question.** The City cancels 84% of the second reports of an animal, which makes sense: it knows already. But it also cancels 29% of the *first* ones, where nobody had reported anything at that corner for two weeks. Why? There are two answers, and for this project they mean opposite things.

- **It was reported somewhere else as well.** Three out of four reports give a postal code and not a corner. If somebody calls from the house next to the corner, we can't see that it is the same animal. Then the animal was real, and the corner is right.
- **There was nothing to pick up:** gone already, a mistake, the caller changed their mind. Then some of our events were never an animal we should count, and a place could be on our lists because of them.

**What the City says.** The description that comes with the data names as reasons for cancelling: the call was cut off, the caller doesn't want the request or takes it back, or it was made by mistake, "etc.". A City guide for its divisions
(https://toronto.atlassian.net/wiki/spaces/TSKB/pages/2448228371, from 2022) also names duplicates, and says that 311 can't cancel the requests of Animal Services itself. Neither says what happens when a crew finds nothing.

**What we have looked at:** the share of cancelled requests in the whole city, by year, month, weekday and hour, and by size of road (2026-12-26). It is 35% at intersections and 20% at addresses. It changes a lot from year to year (24% in 2014, 52% in 2025), so
the habits of an office are in it too. Nothing by place, and nothing about what came before or after a cancelled report.

### Part 1: why

**The idea.** A request is a duplicate because of an *earlier* one. So if the cancelled first reports are duplicates, there have to be more reports than usual around them **before**, and not after. If there was nothing to pick up, before and after look alike.

**How it is measured.**
- First reports at the 19,337 intersections, as in `tools/eyes`: none at that corner in the 14 days before. 2013 to November 2026.
- For each one the other reports of dead wildlife in the same ward are counted, at addresses and at other corners, in the 3 days before and in the 3 days after.
- Before minus after is what is left when everything is taken out that is the same on both sides: the season, a wave of sickness, a ward with many reports. If the City cancels more after a busy time, before would be higher without any duplicate. That happens in the whole city at once, so the same difference in all other wards, scaled to this one, is subtracted.
- What remains, per cancelled first report, is *the share that has an earlier report of the same animal*. It is a lower limit: third reports, which come after, and those across the border of a ward make it smaller.
- The same for first reports that weren't cancelled. There it should be below zero, because *their* duplicates come later.

**The verdict.** The 95% interval comes from drawing whole months again, 2,000 times.

| The share with an earlier report | Verdict |
|---|---|
| the whole interval at or above 50% | mostly the same animal, reported somewhere else as well |
| the interval above 0 and below 50% | some of them are, but at least half can't be explained like that by what we see |
| the interval includes 0 and is below 50% | nothing speaks for duplicates |
| anything else | we can't tell |

**The same in other ways:** with 1, 7 and 14 days; only addresses; only other corners, and those up to 250 m away; 2013 to 2021 and 2022 to 2026.

**First on invented cities:** the real reports at addresses, and cancelled reports at corners made up so that none, half or all of them are duplicates; and once none, but the City cancels more after a busy week. The method is used only if the verdict is right in at least 80 of 100 cities where none
or all are duplicates, also with the busy weeks. For half of them, the average has to be within 10 points.

### Part 2: does it matter for the places?

Whatever comes out above: suppose the worst, that behind every event in which *all* reports were cancelled there was no animal. Take them all out and look again.

| | It stands if |
|---|---|
| **Big roads:** 12.6 times the events of local streets | still at least 10 times, and the interval above half of that |
| **Ravines:** 1.5 times the events with other requests held equal | the verdict of `tools/recheck` is still "it stands" |
| **Odd places:** 25 are named, corners chosen from half of the years have 2.5 times what is expected in the other half | the check still holds, and no fewer of the 25 stay odd than when equally many events are taken out by chance |

The last one needs chance as a yardstick, because with a third fewer events some places drop out by bad luck alone. The same number of events in each road class and year is taken out at random, 200 times. If fewer of the 25 stay than in 95% of those, then cancelled events pile up at the places we name, and that will be said
at the top of the list.

**Each of the 25 gets a mark:** whether it stays odd when only events count in which at least one report wasn't cancelled. The suggestions for a first visit follow those marks.

**What it can't say.** Whether a crew really found an animal: "completed" may also mean that somebody went there. And still nothing about why it died.

### Later the same day: a trap, and the method tried out

Still before anything has been computed about the real cancelled reports.

**A trap the plan had missed.** Suppose a crew falls behind after a busy week and cancels more. Then there are more reports before the cancelled ones than after, and it looks like duplicates. The plan takes that out when it happens in the whole city, but not when it
happens in one area. So there is a second comparison now, with only the four nearest wards instead of all others: a crew works in several wards, but one animal lies in one. **The verdict counts only if both comparisons give the same one.** Otherwise it is "we can't tell".

**The tool** is `tools/cancelled`. On invented cities, 100 of each kind:

| What is true there | Found, against all other wards | Against the nearest four | The verdict |
|---|---|---|---|
| none are duplicates | -1% | -1% | "nothing speaks for duplicates" in 97 |
| all are | 119% | 117% | "mostly the same animal" in 100 |
| none, but the City cancels more after a busy week | 0% | 0% | "nothing speaks for duplicates" in 95 |
| half are | 59% | 58% | "can't tell" in 54, "mostly the same animal" in 46 |
| none, but more after a busy week in that ward and the nearest | 19% | 1% | "can't tell" in 95 |
| none, but more after a busy week in that ward alone | 54% | 53% | "can't tell" in 93, "mostly the same animal" in 7 |

The first four are the ones from the plan, and by its rule the method is used. Three things to remember when reading the answer:

- **It reads high,** by up to a fifth. Reports come in clusters, and a duplicate comes at the end of one. The plan called the share a lower limit. That is wrong.
- **"Mostly" can also come out where it is just half.**
- **A crew that falls behind in one single ward** can't be told from duplicates by this number. The days can: duplicates get fewer the longer ago the first report was, and a busy week weighs the same on each of its days. So the excess is also shown day by day. And corners up to 250 m away
  are too close for any ward's busy week to matter.

Two reviews of the tool led to changes before the answer. First reports within days of a change in the names of the wards (the City drew new ones in 2018) are left out, because before and after would lie in different wards. All steps of the
day-by-day view look at the same first reports. And the threshold for the 25 places really means 95% now.

## 2026-12-27: what are the cancelled first reports? (the answer)

Run once the tool was public (commit 5e4c833).

**Mostly the same animal, reported by somebody else as well. And the places stand without them.** But the first half of that isn't what the planned test says. The test was built on something that turned out to be wrong.

### What the planned test says

| Has an earlier report of the same animal | Against all other wards | Against the nearest four |
|---|---|---|
| cancelled first reports | 15% (7% to 24%) | 15% (6% to 23%) |
| first reports that weren't cancelled | -16% (-22% to -11%) | -15% (-21% to -9%) |

By our table that is "some of them are, but at least half can't be explained like that". Within one day it is 24%, and after that there is nothing. With 7 or 14 days, or from 2022 on, the verdict would be "nothing speaks for duplicates".

### Why that is wrong

The plan took for granted that of two reports about one animal the City cancels the *later* one. We should have checked that first. At corners with two reports within 12 hours:

| | 2013 to 2021 | 2022 to 2026 |
|---|---|---|
| only the second is cancelled | 42% | 29% |
| both are | 41% | 59% |
| only the first is | 9% | 7% |
| neither is | 9% | 5% |

So in half of the cases or more the first one is cancelled too. Then there are as many reports after it as before, and before minus after sees nothing.

### What we measured instead

This was added after the answer, and is marked like that in the tool. It asks how many first reports have *any* other report of the same animal in their ward, up to a day before or after. The yardstick is the same weekdays and hours a week away.

| With another report of the same animal | Cancelled first reports | Not cancelled |
|---|---|---|
| any | **74%** (70% to 77%) | 17% (12% to 21%) |
| one that wasn't cancelled | **65%** (61% to 68%) | 10% (5% to 14%) |

In the invented cities this is right to within 4 points. Quiet wards weigh more in it. When all count alike it is 70%, so we say about seven in ten.

**Couldn't it be that the City just cancels more on a busy day?** Then there would be more reports everywhere on that day. There are more close by:

| Other reports at corners on the same day | Cancelled first reports: extra, as a multiple of what is usual there |
|---|---|
| up to 250 m away | 12.5 times |
| 250 to 500 m | 4.0 times |
| 500 m to 1 km | 0.8 times |
| 1 to 2 km | 0.2 times |
| farther | less than 0.1 times |

So people report the same animal at places up to about a kilometre apart, and the City finds out that it is one.

**What follows from it.**
- **"Cancelled" mostly doesn't mean that there was no animal.** Of 100 first reports 71 are kept, about 21 are cancelled and have company, and about 8 are cancelled without any. About those 8 we know nothing.
- **We count some animals twice.** About one in five cancelled first reports has a kept one at a corner in the same ward. That makes about 6 of 100 first reports. Which of the two corners is the right one, the data doesn't say.
- Leaving out events in which everything was cancelled is probably the better way to count, and not only the stricter one. For now nothing changes: the forecasts for 2027 were planned with all events, and they stay like that.

### Does it matter for the places?

All 10,373 events (28%) in which every report was cancelled taken out:

| | With all events | Without those | |
|---|---|---|---|
| Big roads, times local streets | 12.6 (9.7 to 16.5) | 13.1 (9.9 to 17.3) | it stands |
| Near a ravine, other requests held equal | 1.50 (1.35 to 1.68) | 1.55 (1.39 to 1.74) | it stands |
| Odd places, in years that had no part in choosing them | 2.49 (2.12 to 2.84) | 2.73 (2.31 to 3.22) | it holds |

If anything, all three get clearer.

**Of the 25 named places 15 stay far above what is expected.** With as many events taken out by chance it would be 18 on average, and at least 15 in 95% of the cases. So it stands, but only just.

| | Where | Events | Without the cancelled ones | Stays | Would stay by chance |
|---|---|---|---|---|---|
| 1 | Sheppard Ave E / Neilson Rd | 80 | 66 | **yes** | 100% |
| 2 | Kingston Rd / Port Union Rd / Sheppard Ave E | 64 | 48 | **yes** | 100% |
| 3 | Ellesmere Rd / Neilson Rd | 58 | 43 | **yes** | 100% |
| 4 | Dundas St W / Royal York Rd / Royal York S Dundas E Ramp | 54 | 44 | **yes** | 100% |
| 5 | Bayview Ave / Moore Ave | 61 | 39 | no | 87% |
| 6 | Sheppard Ave E / Meadowvale Rd / Meadowvale Rd Trl | 54 | 47 | **yes** | 100% |
| 7 | Don Mills Rd / Eglinton Ave E | 58 | 42 | **yes** | 94% |
| 8 | York Mills Rd / Wilson Ave / Yonge St | 64 | 42 | no | 39% |
| 9 | Park Rd / Rosedale Valley Rd / Rosedale Valley Trl | 61 | 48 | **yes** | 32% |
| 10 | Ellesmere Rd / Morningside Ave | 55 | 42 | no | 58% |
| 11 | Finch Ave E / Leslie St | 58 | 46 | no | 35% |
| 12 | Dufferin St / Steeles Ave W | 44 | 39 | **yes** | 100% |
| 13 | St Clair Ave E / Warden Ave | 52 | 40 | no | 40% |
| 14 | Bathurst St / Sheppard Ave W | 51 | 33 | no | 36% |
| 15 | York Mills Rd / Chipstead Rd / Banbury Rd | 41 | 39 | **yes** | 99% |
| 16 | Sheppard Ave E / Twyn Rivers Dr | 45 | 40 | **yes** | 50% |
| 17 | Martin Grove Rd / Mercury Rd / Westhumber Blvd | 42 | 34 | **yes** | 86% |
| 18 | Bathurst St / Codsell Ave | 39 | 30 | **yes** | 92% |
| 19 | Lawrence Ave E / Scarborough Golf Club Rd | 38 | 21 | no | 96% |
| 20 | Bayview Ave / Post Rd | 42 | 25 | no | 46% |
| 21 | Martin Grove Rd / Porterfield Rd | 39 | 31 | **yes** | 65% |
| 22 | Mount Pleasant Rd / Roxborough Dr | 37 | 24 | no | 48% |
| 23 | Eglinton Ave E / Pharmacy Ave | 35 | 26 | **yes** | 66% |
| 24 | Crescent Town Rd / Dawes Rd | 34 | 29 | **yes** | 69% |
| 25 | Steeles Ave E / Yonge St / Steeles Ave W | 31 | 21 | no | 63% |

A "no" doesn't mean that the place is harmless. All of them still have more events than most corners in the city. Most of them were close to the line from the start: with fewer events they would drop out half of the time whatever is taken away. Only two are different, Lawrence Ave E / Scarborough Golf Club Rd and
Bayview Ave / Moore Ave, where unusually many events were cancelled. Among 25 places one or two like that can be chance.

**The 15 with a "yes" are the ones we can name with the most confidence.** The three suggestions for a first visit are all among them: Martin Grove Rd (both corners), Sheppard Ave E from Twyn Rivers Dr to Meadowvale Rd (both corners), and Ellesmere Rd / Neilson Rd.

**What it can't say.** That these animals were hit by a car: see "Read this first" in the README. Or whether a crew really found one, even where a request was completed.
