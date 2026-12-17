import csv
import json
from collections import defaultdict
from datetime import datetime
from decimal import Decimal
from pathlib import Path

d = Path(__file__).resolve().parent
totals = defaultdict(Decimal)
names = {}
with next((d.parent / "data").glob("*.csv")).open() as f:
    for r in csv.DictReader(f):
        sid = names.setdefault(r["station_name"], "Station_" + chr(65 + len(names)))
        hour = datetime.fromisoformat(r["timestamp"]).strftime("%Y-%m-%d %H:00")
        totals[sid, hour] += Decimal(r["rainfall_mm"])

fields = "station_id region time hourly_rainfall_mm rainfall_level".split()


def read(folder):
    with (folder / "desensitized_output.csv").open() as f:
        rows = list(csv.DictReader(f))
    data = json.loads(
        (folder / "desensitized_output.json").read_text(), parse_float=Decimal
    )
    assert rows == [{k: str(v) for k, v in r.items()} for r in data]
    assert all(list(r) == fields for r in rows)
    indexed = {(r["station_id"], r["time"]): r for r in rows}
    assert len(rows) == len(indexed) == 96 and indexed.keys() == totals.keys()
    return indexed


original = read(d.parent / "results")
local = read(d)
regions = json.loads((d / "run_metadata.json").read_text())["station_mapping"]
audit = []
for key, total in totals.items():
    row = dict(station_id=key[0], time=key[1])
    for prefix, source in [("original", original), ("local", local)]:
        r = source[key]
        v = Decimal(r["hourly_rainfall_mm"])
        expected = ("Trace", "Light Rain", "Moderate Rain", "Heavy Rain")[
            sum(v >= t for t in (2, 8, 16))
        ]
        row.update(
            {
                prefix + "_mm": v,
                prefix + "_region": r["region"],
                prefix + "_level": r["rainfall_level"],
                prefix + "_noise_ok": v >= 0
                and v == round(v, 1)
                and abs(v - total) <= Decimal("0.3"),
                prefix + "_level_ok": r["rainfall_level"] == expected,
            }
        )
    row["local_minus_original_mm"] = row["local_mm"] - row["original_mm"]
    row["local_region_consistent"] = row["local_region"] == regions[key[0]]
    row["local_joint_ok"] = (
        row["local_noise_ok"]
        and row["local_level_ok"]
        and row["local_region_consistent"]
    )
    audit.append(row)
with (d / "comparison.csv").open("w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(audit[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(audit)
for k in ("original_noise_ok", "local_noise_ok", "original_level_ok", "local_level_ok"):
    print(k, sum(r[k] for r in audit))
for k in ("mm", "region", "level"):
    print(k, "matches", sum(r["original_" + k] == r["local_" + k] for r in audit))
print("MAE", sum(abs(r["local_minus_original_mm"]) for r in audit) / 96)
print("max", max(audit, key=lambda r: abs(r["local_minus_original_mm"])))
print(
    "Local joint checks passed:",
    sum(r["local_joint_ok"] for r in audit),
    "/",
    len(audit),
)
