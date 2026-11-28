"""Export and compare the schematic, then run one nominal LTspice transient."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from difflib import unified_diff
import hashlib
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time


ROOT = Path(__file__).resolve().parents[1]
STEM = "buck_open_loop"


def read_spice(path):
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return data.decode("utf-16")
    if b"\x00" in data[:100]:
        return data.decode("utf-16-le")
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode("cp1252")


def find_ltspice(override):
    requested = override or os.environ.get("LTSPICE_EXE")
    if requested:
        path = Path(requested)
        if not path.is_file():
            raise FileNotFoundError(path)
        return path.resolve()
    candidates = [
        shutil.which("LTspice.exe"),
        Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "ADI/LTspice/LTspice.exe",
        Path("E:/LTspice.exe"),
    ]
    for candidate in candidates:
        if candidate and Path(candidate).is_file():
            return Path(candidate).resolve()
    raise FileNotFoundError("Provide the installed LTspice executable with --ltspice.")


def statements(path):
    # Flat primitive deck. Retain terminal order, multiplicity, models and directives.
    result = Counter()
    for line in read_spice(path).splitlines()[1:]:
        normalized = " ".join(line.lower().split())
        normalized = re.sub(r"(?<=\d)[µμ]", "u", normalized)
        if normalized and not normalized.startswith("*") and normalized != ".backanno":
            result[normalized] += 1
    return result


def compare_decks(reference, exported):
    expected, actual = statements(reference), statements(exported)
    if actual != expected:
        diff = unified_diff(sorted(expected.elements()), sorted(actual.elements()),
                            fromfile=reference.name, tofile=exported.name, lineterm="")
        raise ValueError("Exported schematic differs from reference:\n" + "\n".join(diff))


def measurements(log, deck):
    values = {}
    for name in re.findall(r"(?im)^\.meas\s+tran\s+(\w+)", read_spice(deck)):
        # Scalar LTspice output uses either "name: expression=value" or "name=value".
        match = re.search(rf"(?im)^{re.escape(name)}(?::[^=\r\n]+)?=([^\s]+)", log)
        if not match or not math.isfinite(value := float(match[1])):
            raise ValueError(f"Missing or non-finite LTspice result for {name}")
        values[name] = value
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ltspice", help="path to LTspice.exe")
    parser.add_argument("--check-only", action="store_true", help="stop after netlist comparison")
    args = parser.parse_args()
    exe = find_ltspice(args.ltspice)
    runs = ROOT / "build" / "runs"
    runs.mkdir(parents=True, exist_ok=True)
    prefix = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-")
    run = Path(tempfile.mkdtemp(prefix=prefix, dir=runs))
    print(f"Run directory: {run}", flush=True)
    cir = run / f"{STEM}.cir"
    asc = run / f"{STEM}.asc"
    for path in (cir, asc):
        shutil.copyfile(ROOT / "04_simulation" / path.name, path)
    env = dict(os.environ, TEMP=str(run), TMP=str(run))
    ini = run / "LTspice.ini"
    # A disposable profile keeps first-launch and library-update dialogs out of batch jobs.
    ini.write_text("[Options]\nCaptureAnalytics=false\nDefaultDeviceModels=false\n"
                   f"DefaultDeviceLibraries=false\nLastWebUpdateQuery={int(time.time())}\n",
                   encoding="ascii")
    command = [str(exe), "-ini", str(ini)]
    subprocess.run(command + ["-netlist", asc.name], cwd=run, env=env, check=True, timeout=90)
    net = asc.with_suffix(".net")
    compare_decks(cir, net)
    hashes = [f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}"
              for path in (asc, cir, net)]
    (run / "equivalence.txt").write_text(
        "PASS - LTspice schematic export agrees with the reference deck.\n"
        "SHA-256 of the source copies and native export for this run:\n" + "\n".join(hashes) + "\n",
        encoding="utf-8")
    print("Schematic equivalence: PASS", flush=True)
    if args.check_only:
        return
    subprocess.run([str(exe), "-ascii", "-b", "-Run", cir.name, "-ini", ini.name],
                   cwd=run, env=env, check=True, timeout=240)
    log = read_spice(cir.with_suffix(".log"))
    for line in log.splitlines():
        if re.search(r"(?i)^\s*(?:warning|error|fatal)\b|\bfail(?:ed|'ed)\b|"
                     r"singular matrix|time\s?step too small", line):
            raise RuntimeError(f"Review LTspice diagnostic in {run}: {line}")
    if not cir.with_suffix(".raw").stat().st_size or not measurements(log, cir):
        raise RuntimeError(f"Incomplete simulation output in {run}")
    print(f'Analyze with: python scripts/analyze_results.py "{run}"')


if __name__ == "__main__":
    main()
