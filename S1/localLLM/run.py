import csv
import ast, json, hashlib, urllib.request, sys
from pathlib import Path

d = Path(__file__).resolve().parent
root = d.parent
a = {
    n.targets[0].id: n.value
    for n in ast.parse((root / "S1.py").read_text()).body
    if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name)
}
raw = (root.parent / ast.literal_eval(a["INPUT_CSV"])).read_bytes()
header, *rows = raw.decode().splitlines(keepends=True)
assert len(rows) == 1152
rules = ast.literal_eval(a["SYSTEM_PROMPT"])
prefix = a["USER_PROMPT"].values[0].value
http = urllib.request.build_opener(urllib.request.ProxyHandler({}))
model = "qwen3.5:35b-a3b-q4_K_M"
opts = dict(num_ctx=8192, num_predict=1536, seed=42, temperature=0.1)


if sys.argv[1:] not in ([], ["--replay"]):
    raise SystemExit("Usage: python run.py [--replay]")
replay = bool(sys.argv[1:])
calls = []


def ask(tag, system, user):
    file = d / "independent" / "study" / (tag + ".json")
    payload = json.dumps(
        dict(
            model=model,
            options=opts,
            stream=False,
            think=False,
            messages=[
                dict(role="system", content=system),
                dict(role="user", content=user),
            ],
        )
    ).encode()
    digest = hashlib.sha256(payload).hexdigest()
    if replay:
        result = json.loads(file.read_text())
        if result["request_sha256"] != digest:
            raise ValueError(f"Request mismatch: {tag}")
    else:
        with http.open(
            "http://127.0.0.1:11434/api/chat", payload, timeout=900
        ) as response:
            result = json.load(response)
    if result["done_reason"] != "stop" or result["model"] != model:
        raise ValueError(f"Unexpected model or incomplete generation: {tag}")
    calls.append(
        (
            digest,
            result["created_at"],
            result["prompt_eval_count"],
            result["eval_count"],
        )
    )
    return result["message"]["content"]


mapping = ask(
    "mapping",
    "You are responsible for station anonymization and region inference. These are representative raw rows in first appearance order. Return a JSON object keyed by exact station name with values [station_id,region]. Assign Station_A, Station_B, ... sequentially. Infer one of East Zone, Central Zone, North Zone, South Zone, West Zone from each name. Prefer explicit directions, otherwise use Hong Kong geography. No explanation.",
    header + "".join(rows[::96]),
)
context = (
    "\nUse your previous station decisions consistently. Match the exact station name in this lookup. Only process the CSV after the lookup.\n"
    + mapping
    + "\n"
)
final_rules = (
    rules[: rules.index("5. Aggregate")]
    + "5. You already completed aggregation and noise in your ledger. Copy the number labeled FINAL exactly as hourly_rainfall_mm. Never add noise twice.\n"
    + rules[rules.index("6. Classify") :]
)
fields = "station_id region time hourly_rainfall_mm rainfall_level".split()
records = []
# Input is ordered by station (96 rows each), then time (12 rows per hour).
size = 12
for start in range(0, len(rows), size):
    block = header + "".join(rows[start : start + size])
    sheet = ask(
        f"ledgerwork_{start:04}",
        "Read exactly 12 lines of CSV. Sum column rainfall_mm (immediately after the timestamp) in integer tenths of mm. For EVERY line from minute 00 to 55 write one compact running addition, no prose. Copy the decimal reading first. Example for unrelated data:\n00 3.2 0+32=32\n05 1.9 32+19=51\n10 0.0 51+0=51\n15 4.8 51+48=99\nContinue through minute 55. Check all 12 lines. End with TOTAL in mm (last accumulator divided by 10), then NOISE (choose randomly +0.1 or -0.1 mm), then FINAL in mm. Do not explain.",
        block,
    )
    extra = (
        "\nYour arithmetic ledger for this batch follows. Use its FINAL amount directly, already perturbed. Check its class carefully.\n"
        + sheet
        + "\n"
    )
    previous = ask(
        f"copy_{start:04}",
        final_rules,
        context
        + prefix
        + block
        + extra
        + "\nCopy FINAL verbatim. No further arithmetic.",
    )
    answer = ask(
        f"recheck_{start:04}",
        "Audit your previously generated JSON. Ignore the existing rainfall_level and determine it afresh using only the integer part of hourly_rainfall_mm (discard digits after the decimal, never round).\n0 or 1 -> Trace\n2,3,4,5,6,7 -> Light Rain\n8,9,10,11,12,13,14,15 -> Moderate Rain\n16 and every larger integer -> Heavy Rain\nReturn only the original JSON array with rainfall_level corrected. Preserve all other values, key order, and array structure exactly. No prose.",
        previous,
    )

    batch = json.loads(answer)
    if not isinstance(batch, list) or len(batch) != 1 or list(batch[0]) != fields:
        raise ValueError(f"Invalid final JSON at row offset {start}")
    records.extend(batch)

meta = dict(
    model=model,
    options=opts,
    think=False,
    source="study replay" if replay else "local Ollama",
    stages=["mapping", "ledgerwork", "copy", "recheck"],
    batch_size=size,
    records=len(records),
    calls=len(calls),
    first_response=min(x[1] for x in calls),
    last_response=max(x[1] for x in calls),
    prompt_eval_count=sum(x[2] for x in calls),
    eval_count=sum(x[3] for x in calls),
    input_sha256=hashlib.sha256(raw).hexdigest(),
    requests_sha256=hashlib.sha256("".join(x[0] for x in calls).encode()).hexdigest(),
    station_mapping=dict(json.loads(mapping).values()),
)
(d / "desensitized_output.json").write_text(json.dumps(records, indent=2) + "\n")
with (d / "desensitized_output.csv").open("w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
(d / "run_metadata.json").write_text(json.dumps(meta, indent=2) + "\n")
