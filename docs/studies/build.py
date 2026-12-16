"""Recompute the page and its records. No network, Git or deployment operations."""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

for key in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
sys.dont_write_bytecode = True
if not __debug__:
    raise RuntimeError("Checks require Python assertions. Run without -O.")
import bridge
import calibration
import marking
import live
import reciprocal
import signed
import transfer
import subgroups
import sympy as sp
import selection
import hodge
import pointcheck
import polarity
import substrate
import transport

ROOT = Path(__file__).resolve().parent
FILES = """README.md STUDY.md PLAN.md FOLLOWUP.md CONTRIBUTING.md history.html
framework.html lab.css page.in build.py bridge.py hodge.py observer.py pointcheck.py
polarity.py substrate.py transport.py choice.in CHOICE.md SELECTION-PLAN.md
COVERAGE-PLAN.md selector.py selection.py calibration.py marking.py
TRANSFER-PLAN.md LIVE-PLAN.md TRANSFER.md replay.json transfer.in
transfer.py live.py subgroups.py reciprocal.py signed.py REFERENCE.md
REFERENCE-PLAN.md NOISE-PLAN.md orientation.py orientation-input.json
orientation.json reference.in""".split()


def table(rows):
    return "\n".join("<tr>"+"".join(f"<td>{v}</td>" for v in row)+"</tr>" for row in rows)


def display(result):
    body = (ROOT / "page.in").read_text(encoding="utf-8")
    names = dict(hidden="Hidden state", absent="No hidden state", same_clock="Same clock",
                 instrument="Sensor memory", even_sensor="Even sensor", odd_sensor="Odd sensor",
                 locked="Locked histories")
    def pct(x):
        return f"{100*x:.3f}%"
    rows = result["substrate"]["summary"]
    data = {"passes": str(rows[0]["passes"])}
    data["temporal"] = table([
        [names[r["case"]]+f' · σ {r["noise"]}', f'{r["installs"]}/{r["count"]}',
         "—" if r["slow"] is None else f'{r["slow"]:.2f}',
         *(pct(r["errors"][k]) for k in ("old", "one_edge", "selected"))] for r in rows])
    data["followup"] = table([
        [names[r["case"]], f'{r["installs"]}/{r["count"]}', int(r["rank"]),
         pct(r["old"]), pct(r["selected"]), f'{r["improved"]}/{r["count"]}']
        for r in result["polarity"]["summary"]])
    data["fields"] = table([["Real", 5, result["cycle"]["rank"], 6]]+
                           [["Mod "+p, *v] for p,v in result["cycle"]["modular_ranks"].items()])
    data["local"] = table([[r["p"], ", ".join(r["cyclotomic"]) or "None", r["hom_dimension"],
                            str(r["max_rank"])+" / 4"] for r in result["transport"]["local"]])
    data["unmarked"] = str(result["transport"]["control"]["unmarked_dimension"])
    for key, value in data.items():
        assert "@@"+key+"@@" in body
        body = body.replace("@@"+key+"@@", value)
    assert "@@" not in body
    return body


def render_choices(record):
    page = (ROOT / "choice.in").read_text(encoding="utf-8")
    summary = record["summary"]
    rows = record["rows"]
    names = {"half": "Half-pairings", "pair": "Ordinary pairings",
             "inverse": "Inverse coordinates", "mark3": "Mark 3", "mark1": "Mark 1"}
    def label(row):
        return " + ".join(names[s] for s in next(iter(row["bundles"])).split("+"))
    summary_rows = []
    for p in (2, 3, 5, 7):
        group = {r["task"]: r for r in rows if r["p"] == p and r["pool"] == "all"}
        a, b = group["full"], group["total"]
        summary_rows.append([f"Mod {p}", label(a), a["cost"], label(b), b["cost"]])
    data = {k: f"{v:,}" for k, v in summary.items() if isinstance(v, int)}
    data.update(table=table(summary_rows), rows=json.dumps(rows),
                gram=json.dumps(selection.A.tolist()), inverse=json.dumps(selection.B.tolist()),
                drift=str(record["controls"]["changed_errors"]),
                nonlinear=str(record["controls"]["nonlinear_missed"]))
    for key, value in data.items():
        page = page.replace("@@"+key+"@@", value)
    assert "@@" not in page
    return page.encode("utf-8")


def transfer_page(record, replay):
    body = (ROOT/"transfer.in").read_text(encoding="utf-8")
    tests = record["transfer"]["groups"]
    assert sum(tests[k]["alarm"] for k in ["sign", "offset", "linear", "mixed"]) == 360
    assert (tests["mixed"]["unit_alarm"], tests["mixed"]["alarm"]) == (0, 96)
    assert tests["hidden"]["raw"] == 96 and tests["hidden"]["alarm"] == 0
    names = dict(clean="Recalibrated", sign="Silent sign reversal", offset="Offset",
                 linear="Linear change", mixed="Mixed quadratic", hidden="Harmless shift",
                 cubic="Cubic", late="After calibration")
    fields = record["live"]["fields"]
    assert all(sum(f["optimized"]["missed"]) <= sum(f["fixed"]["missed"]) for f in fields)
    assert record["subgroups"]["fixed_passes"] == 15
    assert replay["matched_fresh"] and replay["checks16"] == [15, 9, 54, 45]
    assert replay["checks17"] == [20, 10, 62, 7] and sum(replay["overlaps17"]) == 58
    assert replay["determinant"] == "1/12" and replay["overlaps16"] == 108
    loops = replay["observations"]
    assert len(loops) == 9 and sum(v["steps"] for v in loops) == 3467
    prod = sp.eye(2)
    for v in loops:
        m = sp.Matrix(v["matrix"])
        assert m.det() == 1
        prod = m*prod
    assert sp.Matrix([[1,2],[0,1]])*prod == sp.eye(2)
    data = dict(faults=table([[names[k], r["harmful"], r["unit_alarm"], r["raw"], r["alarm"]]
                              for k, r in tests.items()]),
                missed=f'{sum(sum(f["fixed"]["missed"]) for f in fields):,}',
                loops=table([[v["name"], v["matrix"], v["steps"], v["refinements"]] for v in loops]),
                steps=f'{sum(v["steps"] for v in loops):,}',
                retries=sum(v["refinements"] for v in loops),
                jsum=replay["j_sum"].lstrip("[")[:15], fixed=record["subgroups"]["fixed_passes"],
                classes=table([[tag, tuple(vec), vec[0] % 2, vec[0] % 3]
                               for tag, vec in zip(["β", "β′", "−β′", "−β"],
                                                   record["subgroups"]["generators"])]))
    for k, v in data.items():
        body = body.replace("@@"+k+"@@", str(v))
    assert "@@" not in body
    return body.encode("utf-8")


def review(result):
    # If a result changes the editorial conclusions, require a new reading of the page.
    a, b, c, d, e = result["substrate"]["summary"]
    assert a["passes"] >= 10 and a["errors"]["one_edge"] < .01
    assert c["installs"] == d["installs"] == 0 and e["installs"] == 12
    assert d["errors"]["old"] > .1 and e["errors"]["selected"] >= e["errors"]["old"]
    f = {r["case"]: r for r in result["polarity"]["summary"]}
    assert f["same_clock"]["improved"] == 12 and f["same_clock"]["rank"] == 2
    assert f["even_sensor"]["installs"] == f["locked"]["installs"] == 0
    assert f["odd_sensor"]["installs"] == 12 and f["odd_sensor"]["improved"] == 0
    t = result["transport"]
    assert [(r["p"], r["max_rank"]) for r in t["local"]] == [(7,0), (11,0), (13,2), (17,0)]
    assert t["local"][2]["cyclotomic"] == {"1":2, "2":2}
    assert t["control"]["unmarked_dimension"] == 4 and t["orders_tested"] == 53


def rounded(value):
    if isinstance(value, dict):
        return {k: rounded(v) for k,v in value.items()}
    if isinstance(value, list):
        return [rounded(v) for v in value]
    if isinstance(value, float):
        return round(value, 10)
    return value


def encode(data):
    return (json.dumps(data, indent=1, allow_nan=False)+"\n").encode("utf-8")


def fourth_page(files, study):
    body = files["reference.in"].decode()
    n = study["interactions"]
    rows = [("Average", n["free"], "No unique zero"),
            ("Addition", n["fixed"], "Shared zero"),
            ("Product", n["unit"], "Shared zero and unit")]
    noise = [[eps, c["certified"], c["abstained"], c["wrong_certified"], c["naive_reversed"]]
             for eps, c in study["noise"].items()]
    fields = {"SUMMARY":table(rows), "NOISE":table(noise),
              "RETURNS":format(n["held_out_returns"], ","),
              "TWINS":str(n["indistinguishable_twins"]),
              "BRANCHES":json.dumps(json.loads(files["orientation.json"])["tests"])}
    for key, value in fields.items():
        assert body.count("@@"+key+"@@") == 1
        body = body.replace("@@"+key+"@@", value)
    assert "@@" not in body
    return body.encode()


def produce():
    counts = hodge.run()
    check = pointcheck.run(counts)
    results = dict(substrate=substrate.run(), polarity=polarity.run(),
                   cycle=bridge.run(), transport=transport.run(counts))
    review(results)
    choices = selection.run()
    choices["coverage"] = calibration.run()
    summary = choices["summary"]
    assert (summary["certified"], summary["abstained"], summary["cheaper"]) == (540, 36, 5)
    assert summary["predictions"] == 446796 and summary["full_costs"] == [3, 5, 1, 1]
    assert choices["marking"]["G"] == [2, 2, 2, 18]
    assert choices["marking"]["inverse"] == [1, 1, 2, 6]
    assert [(marking.G/2).det(), marking.N.det()] == [9, 12]
    cov = choices["coverage"]
    assert sum(v["deficient_deferred"] for v in cov.values()) == 576
    assert [sum(v[k] for v in cov.values()) for k in
            ("selected", "uncertain", "impossible", "resolved_by_mark")] == [504, 36, 36, 36]
    files = {name: (ROOT / name).read_bytes().replace(b"\r\n", b"\n") for name in FILES}
    output = {"arithmetic.json": encode(counts), "pointcheck.json": encode(check),
              "results.json": encode(rounded(results)), "index.html": display(results).encode()}
    output.update({"choice.json": encode(choices), "choice.html": render_choices(choices)})
    third = dict(transfer=transfer.run(), subgroups=subgroups.run(), live=live.run())
    output["transfer.json"] = encode(third)
    output["transfer.html"] = transfer_page(third, json.loads(files["replay.json"]))
    print("PASS | 96 transfers, live controls, 24 basis changes and saved replay invariants")
    fourth = dict(interactions=reciprocal.run(), noise=reciprocal.noise(),
                  witness=signed.witness(), saved_period_checks=signed.verify_record(files))
    output["reference.json"] = encode(fourth)
    output["reference.html"] = fourth_page(files, fourth)
    print("PASS | 144 worlds, 432 twins, C9 unit pairing and saved interval checks")
    files.update(output)
    sums = "".join(hashlib.sha256(data).hexdigest()+"  "+name+"\n"
                   for name, data in sorted(files.items()))
    output["SHA256SUMS"] = sums.encode()
    files.update(output)
    for name, content in files.items():
        if name.endswith(".html"):
            for ref in re.findall(r'(?:href|src)="([^"]+)"', content.decode()):
                target, _, anchor = ref.partition("#")
                target = target or name
                assert target in files, (name, ref)
                if anchor:
                    assert f'id="{anchor}"' in files[target].decode(), (name, ref)
    return files, output


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--check", action="store_true", help="compare with saved outputs without rewriting")
    cli.add_argument("--export", type=Path, help="also create a new, isolated static folder")
    args = cli.parse_args()
    if args.check and args.export:
        cli.error("choose --check or --export")
    files, generated = produce()
    for name, data in generated.items():
        path = ROOT / name
        if args.check:
            if path.read_bytes().replace(b"\r\n", b"\n") != data:
                raise SystemExit("Replay differs in "+name)
        else:
            path.write_bytes(data)
    if args.export:
        args.export.mkdir(exist_ok=False)
        for name, data in files.items():
            (args.export / name).write_bytes(data)
    print("PASS | 576 choices and coverage checks | 132 substrate trials | six-cycle | four local tests |",
          len(files), "allowlisted files")


if __name__ == "__main__":
    main()
