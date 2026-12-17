"""Shared by the tools: reading the extracted table and merging reports into events."""
import collections, csv, datetime


def events(rows, days):
    """rows: (place, datetime) pairs. Returns {place: [event start times]}.

    Reports at the same place less than `days` after the one before belong to the
    same event, since several people often report the same animal.
    """
    by = collections.defaultdict(list)
    for where, when in rows:
        by[where].append(when)
    gap = datetime.timedelta(days=days)
    out = {}
    for where, times in by.items():
        times.sort()
        kept = [times[0]]
        last = times[0]
        for t in times[1:]:
            if t - last >= gap:
                kept.append(t)
            last = t  # a chain of reports stays one event
        out[where] = kept
    return out


def wildlife_at_intersections(path, first_year, last_year=None):
    """((street_a, street_b), datetime) for each wildlife report placed at an intersection."""
    out = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            if r["kind"] != "wildlife" or r["place"] != "intersection":
                continue
            when = datetime.datetime.strptime(r["created"], "%Y-%m-%d %H:%M:%S")
            if when.year < first_year or (last_year is not None and when.year > last_year):
                continue
            out.append(((r["street_a"], r["street_b"]), when))
    return out
