#!/usr/bin/env python3
"""HR roster editor for the virtual office. Edits roster.json only (the page reads it on load).
Usage:
  roster_tool.py [--file roster.json] list
  roster_tool.py add --name N --role R --team nile|qissalab --group G [--female] [--head]
  roster_tool.py remove --name N
  roster_tool.py rename --name OLD --to NEW
  roster_tool.py role --name N --to "NEW TITLE" [--group G]
Seats are picked automatically (first free desk in the team's area)."""
import json, sys, argparse
ROWS = [-6.6, -4.2, -1.8, 0.6]
GRID = {"nile": [round(-8.2 - 2.2 * c, 1) for c in range(5)], "qissalab": [round(7.2 + 2.2 * c, 1) for c in range(6)]}
HEAD = {"nile": [round(-16 + 3.2 * i, 1) for i in range(6)], "qissalab": [round(9.5 + 3.6 * i, 1) for i in range(4)]}
def near(a, b): return abs(a - b) < 0.15
def free_seat(people, team, head):
    if head:
        for x in HEAD[team]:
            if not any(p["team"] == team and near(p["x"], x) and near(p["z"], 6.3) for p in people): return x, 6.3
        raise SystemExit("no free head seat")
    for z in (ROWS[:3] if team == "nile" else ROWS):  # nile wing renders 3 desk rows (15 seats); row 0.6 has no desks there
        for x in GRID[team]:
            if not any(p["team"] == team and near(p["x"], x) and near(p["z"], z) for p in people): return x, z
    raise SystemExit("team area is full")
def find(people, name):
    m = [p for p in people if p["name"] == name]
    if len(m) != 1: raise SystemExit(f"{len(m)} matches for {name!r}")
    return m[0]
ap = argparse.ArgumentParser(); ap.add_argument("--file", default="roster.json")
sub = ap.add_subparsers(dest="cmd", required=True)
a = sub.add_parser("add"); a.add_argument("--name", required=True); a.add_argument("--role", required=True); a.add_argument("--team", required=True, choices=["nile", "qissalab"]); a.add_argument("--group", required=True); a.add_argument("--female", action="store_true"); a.add_argument("--head", action="store_true")
r = sub.add_parser("remove"); r.add_argument("--name", required=True)
n = sub.add_parser("rename"); n.add_argument("--name", required=True); n.add_argument("--to", required=True)
j = sub.add_parser("role"); j.add_argument("--name", required=True); j.add_argument("--to", required=True); j.add_argument("--group")
sub.add_parser("list")
o = ap.parse_args(); d = json.load(open(o.file)); P = d["people"]
if o.cmd == "add":
    if any(p["name"] == o.name for p in P): raise SystemExit("name already exists (use a distinct name)")
    x, z = free_seat(P, o.team, o.head)
    P.append({"name": o.name, "role": o.role, "team": o.team, "group": o.group, "head": o.head, "f": o.female, "x": x, "z": z})
    print("added", o.name, x, z)
elif o.cmd == "remove":
    P.remove(find(P, o.name)); print("removed", o.name)
elif o.cmd == "rename":
    find(P, o.name)["name"] = o.to; print("renamed", o.name, "->", o.to)
elif o.cmd == "role":
    p = find(P, o.name); p["role"] = o.to
    if o.group: p["group"] = o.group
    print("role set", o.name, o.to)
else:
    for p in P: print(p["team"], p["group"], p["name"], p["role"], p["x"], p["z"])
    sys.exit(0)
json.dump(d, open(o.file, "w"), ensure_ascii=False, indent=1); open(o.file, "a").write("\n")
