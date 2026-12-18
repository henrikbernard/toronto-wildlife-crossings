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
