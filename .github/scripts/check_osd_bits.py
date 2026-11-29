#!/usr/bin/env python3
"""Fail if two different OSD options in CONF_STR use overlapping status bits.

Git merges can't catch this: upstream and a fork may each add an option on the
same free bits without touching the same lines. Usage: check_osd_bits.py c64.sv [MACRO ...]
Macros listed are treated as defined for `ifdef/`ifndef/`else/`endif.
"""
import re
import sys

src_path, defined = sys.argv[1], set(sys.argv[2:])
text = open(src_path, encoding="utf-8", errors="replace").read().replace("\r", "")

start = text.index("localparam CONF_STR")
end = text.index("};", start)
lines = text[start:end].splitlines()

# Resolve `ifdef/`ifndef/`else/`endif
active, stack, kept = True, [], []
for ln in lines:
    s = ln.strip()
    m = re.match(r"`(ifdef|ifndef)\s+(\w+)", s)
    if m:
        cond = (m.group(2) in defined) == (m.group(1) == "ifdef")
        stack.append((active, cond))
        active = active and cond
        continue
    if s.startswith("`else"):
        parent, cond = stack[-1]
        stack[-1] = (parent, not cond)
        active = parent and not cond
        continue
    if s.startswith("`endif"):
        active = stack.pop()[0]
        continue
    if active:
        kept.append(ln)

entries = re.findall(r'"([^"]*)"', "\n".join(kept))
owners = {}   # bit -> option label
errors = []
for e in entries:
    for item in e.split(";"):
        # option types that own status bits: O, T, R (optionally prefixed by page/hide flags)
        m = re.match(r"^(?:[hHdD]\w)*(?:P\d+)?([OTR])\[(\d+)(?::(\d+))?\],?([^,;]*)", item)
        if not m:
            continue
        hi, lo = int(m.group(2)), int(m.group(3) or m.group(2))
        label = m.group(4).strip() or item
        for b in range(min(hi, lo), max(hi, lo) + 1):
            if b in owners and owners[b] != label:
                errors.append(f"status[{b}]: '{owners[b]}' vs '{label}'")
            owners.setdefault(b, label)

if errors:
    print("OSD status bit collisions:\n  " + "\n  ".join(sorted(set(errors))))
    sys.exit(1)
print(f"OSD bits OK ({len(owners)} bits in use, macros: {sorted(defined) or 'none'})")
