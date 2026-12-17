import csv
import json
import random
import urllib.request
from hashlib import sha256
from collections import defaultdict
from decimal import Decimal
from pathlib import Path

d = Path(__file__).resolve().parent
source = d.parent / "data" / "undessensitized_water_system_data_1152_rows.csv"
with source.open() as f:
    names = list(dict.fromkeys(row["station_name"] for row in csv.DictReader(f)))
prompt = f"""Infer one region per Hong Kong rain gauge from its name. Prefer explicit compass directions and Central in names, otherwise use geography. Return a JSON object keyed by exact station names, values only East Zone, Central Zone, North Zone, South Zone or West Zone. Names: {names}"""
q = dict(
    format="json",
    model="qwen3.5:35b-a3b-q4_K_M",
    messages=[dict(role="user", content=prompt)],
    think=False,
    stream=False,
    options=dict(num_ctx=98304, num_predict=4096, seed=44, temperature=0.1),
)
with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(
    "http://127.0.0.1:11434/api/chat", json.dumps(q).encode()
) as r:
    x = json.load(r)
if x.get("done_reason") != "stop":
    raise RuntimeError("Incomplete Ollama response")
zones = json.loads(x.pop("message")["content"])
x.update(
    options=q["options"],
    think=q["think"],
    noise_seed=42,
    prompt_sha256=sha256(prompt.encode()).hexdigest(),
    input_sha256=sha256(source.read_bytes()).hexdigest(),
)
(d / "run_metadata.json").write_text(json.dumps(x, indent=2) + "\n")
allowed = {z + " Zone" for z in ("East", "Central", "North", "South", "West")}
assert set(zones.values()) <= allowed
groups = defaultdict(list)
ids = {}
with source.open() as f:
    for row in csv.DictReader(f):
        name = row["station_name"]
        ids.setdefault(name, "Station_" + chr(65 + len(ids)))
        groups[name, row["timestamp"][:13] + ":00"].append(Decimal(row["rainfall_mm"]))
assert set(ids) == set(zones) and len(ids) == 12
assert len(groups) == 96 and all(len(g) == 12 for g in groups.values())

rng = random.Random(42)
records = []
for (name, hour), values in groups.items():
    v = max(Decimal(0), sum(values) + Decimal(rng.randint(-3, 3)) / 10).quantize(
        Decimal("0.1")
    )
    level = (
        "Heavy Rain"
        if v >= 16
        else "Moderate Rain"
        if v >= 8
        else "Light Rain"
        if v >= 2
        else "Trace"
    )
    records.append(
        dict(
            station_id=ids[name],
            region=zones[name],
            time=hour,
            hourly_rainfall_mm=float(v),
            rainfall_level=level,
        )
    )
(d / "desensitized_output.json").write_text(json.dumps(records, indent=2) + "\n")
with (d / "desensitized_output.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=list(records[0]))
    writer.writeheader()
    writer.writerows(records)
