"""Export the closed-loop schematic and simulate the verification matrix in LTspice."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time

from run_simulation import ROOT, compare_decks, find_ltspice, measurements, read_spice


SOURCE = ROOT / "04_simulation" / "closed_loop"
STEM = "buck_closed_loop"
LINES = (10.8, 12.0, 13.2)
LOADS = {"light": 250, "boundary": 5 / 0.045, "full": 10}


def cases():
    matrix = {}

    def add(name, kind, line, ohms, step=0, tone=0, maxstep=50e-9, vjump=0):
        matrix[name] = dict(kind=kind, line=line, rbase=ohms, gstep=step, ainj=tone, tmax=maxstep, vjump=vjump)

    for line in LINES:
        for label, ohms in LOADS.items():
            add(f"dc-{line:g}-{label}", "dc", line, ohms)
        add(f"step-{line:g}", "step", line, 250, step=1/10-1/250)
        for label in ("light", "full"):
            add(f"loop-{line:g}-{label}", "loop", line, LOADS[label], tone=0.003)
    add("loop-12-full-half", "loop", 12, 10, tone=0.0015)
    add("loop-12-light-half", "loop", 12, 250, tone=0.0015)
    add("step-12-fine", "refinement", 12, 250, step=1/10-1/250, maxstep=20e-9)
    for label in ("full", "light"):
        add("line-step-"+label, "line-step", 10.8, LOADS[label], vjump=2.4)
    return matrix


def profile(folder):
    ini = folder / "LTspice.ini"
    ini.write_text("[Options]\nCaptureAnalytics=false\nDefaultDeviceModels=false\n"
                   f"DefaultDeviceLibraries=false\nLastWebUpdateQuery={int(time.time())}\n",
                   encoding="ascii")
    return ini


def simulate(exe, root, name, cfg):
    folder = root / name
    folder.mkdir()
    for filename in (STEM + ".cir", "peak_pwm.inc", "bench.inc"):
        shutil.copyfile(root / filename, folder / filename)
    params = " ".join(f"{k}={v:.12g}" for k, v in cfg.items() if k != "kind")
    (folder / "case.inc").write_text("* Verification case " + name + "\n.param " + params + "\n",
                                      encoding="ascii")
    ini = profile(folder)
    subprocess.run([str(exe), "-b", "-Run", STEM + ".cir", "-ini", ini.name],
                   cwd=folder, env=dict(os.environ, TEMP=str(folder), TMP=str(folder)),
                   check=True, timeout=300)
    log = read_spice(folder / (STEM + ".log"))
    issues = re.findall(r"(?im)^.*(?:\bwarning\b|\berror\b|\bfatal\b|\bfail(?:ed|'ed)\b|"
                        r"singular matrix|time\s?step too small).*$", log)
    if issues:
        raise ValueError(f"{name}: investigate " + "\n".join(issues))
    m = measurements(log, folder / "bench.inc")
    if len(m) != 9 or not (folder / (STEM + ".raw")).stat().st_size:
        raise ValueError(f"Incomplete case {name}")
    print(f'{name:24} {m["vavg"]:.5f} V, startup {m["startup_vmax"]:.4f} V / '
          f'{m["startup_ipk"]:.4f} A', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", action="append", choices=cases(), help="repeat to select cases")
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--ltspice")
    args = parser.parse_args()
    exe = find_ltspice(args.ltspice)
    base = ROOT / "build" / "closed_loop"
    base.mkdir(parents=True, exist_ok=True)
    run = Path(tempfile.mkdtemp(prefix=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-"), dir=base))
    print(f"Run directory: {run}", flush=True)
    hashes = {}
    for src in SOURCE.iterdir():
        if src.suffix in (".cir", ".asc", ".inc", ".asy"):
            shutil.copyfile(src, run / src.name)
            hashes[src.name] = hashlib.sha256(src.read_bytes()).hexdigest()
    ini = profile(run)
    subprocess.run([str(exe), "-ini", str(ini), "-netlist", STEM + ".asc"], cwd=run,
                   env=dict(os.environ, TEMP=str(run), TMP=str(run)), check=True, timeout=90)
    net = run / (STEM + ".net")
    # LTspice decorates the schematic's Xreg instance name. Keep the native export.
    comparable = run / "schematic-normalized.net"
    comparable.write_text(re.sub(r"(?im)^X§(?=Xreg\s)", "", read_spice(net)), encoding="utf-8")
    compare_decks(run / (STEM + ".cir"), comparable)
    print("Native schematic netlist matches the reference deck.", flush=True)
    matrix = cases()
    selected = {key: matrix[key] for key in (args.case or matrix)}
    manifest = dict(cases=selected, source_sha256=hashes, schematic_equivalence=True)
    (run / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = [pool.submit(simulate, exe, run, name, cfg) for name, cfg in selected.items()]
        for future in futures:
            future.result()


if __name__ == "__main__":
    main()
