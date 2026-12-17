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

## 2026-12-17: traffic, a first look (not a tool yet, not reviewed)

A quick join in a scratch script, written down so it isn't lost. Treat every number
here as provisional until `tools/` has a tested version.

The city publishes its latest traffic count per location ("Traffic Volumes -
Multimodal Intersection Turning Movement Counts" and "Midblock Vehicle Speed, Volume
and Classification Counts"). 6,145 of the 29,139 compared intersections have a count
of vehicles and pedestrians; about 13,000 touch a street segment with a measured speed.

- **Events follow the number of cars, inside every road class.** Major arterials with
  a 14-hour count, in four equal groups by vehicles: 4.1, 5.7, 8.0 and 16.2 events each
  (median 14,000 to 38,000 vehicles). The same direction on minor arterials,
  collectors and local streets.
- **They don't follow the number of pedestrians on arterials.** Same intersections,
  grouped by pedestrians: 7.5, 9.8, 10.0, 6.7. Rank correlation with events: 0.45 for
  vehicles, -0.05 for pedestrians. If reports mostly measured how many people walk
  past, this would look different. (On local streets both rise together, and there
  cars and pedestrians rise together too.)
- **Speed: no clear answer yet.** On major arterials, events go from 3.3 where the 85th
  percentile speed is about 38 km/h to 6.1-6.5 at 58-67 km/h. But faster arterials
  also carry more cars (rank correlation 0.51), and in the other classes speed makes
  little difference. Speed and volume need to be separated before saying anything.

Why to be careful: the city counts where it has a reason to (signals, complaints), so
these aren't a random sample. Each count is one day. The busiest pedestrian places are
downtown, where there may simply be fewer animals. The speed is measured mid-block on
a street touching the intersection, not at it.

To do it properly: add the two files to `tools/fetch`, scale 8-hour and 14-hour
counts to one measure, and model events on volume, speed, pedestrians and ravine
distance together.

Open questions:
- Tell road deaths from other deaths (drop trail and park junctions; compare with the
  distemper outbreaks).
- Traffic, properly (see the first look above): do events follow volume, speed, or
  both? That would say whether slower traffic could help.
- Time: are the arterial events seasonal in the same way as the rest?
- Day of week against garbage collection days.
- The same records for other cities: ask them.
