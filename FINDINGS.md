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

Open questions:
- Tell road deaths from other deaths (drop trail and park junctions; compare with the
  distemper outbreaks).
- What could be done at a busy arterial near a ravine? Volume can't be changed, so
  the candidates are what road ecology uses: fencing that leads to an existing culvert
  or bridge, and openings under the road. Which of the busiest places already have a
  culvert or bridge nearby? (The city's centreline file marks rivers; bridges need
  another source.)
- One model for volume, speed, pedestrians, road class and ravine distance together,
  as a check on the band-by-band comparisons.
- Time: are the arterial events seasonal in the same way as the rest?
- Day of week against garbage collection days.
- The same records for other cities: ask them.
