"""Run the preserved control matrix and additional loss sensitivities in LTspice 24."""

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

from run_closed_loop import STEM, cases, profile
from run_simulation import ROOT, compare_decks, find_ltspice, measurements, read_spice

SOURCE = ROOT / "04_simulation" / "realistic"
NOMINAL = dict(rcu=.487, resr=.025, rcoreval=3300, iqctrl=.001, tamb=25)


def sensitivities():
    rows = {}
    matrix = cases()
    for load in ("full", "light"):
        rows["precision-"+load] = (dict(matrix["dc-12-"+load], tmax=10e-9), NOMINAL)
        rows["hot-"+load] = (matrix["dc-13.2-"+load], dict(NOMINAL, rcu=.542*(1+.00393*60),
                            rcoreval=1650, iqctrl=.002, tamb=85))
    rows["core-bracket"] = (matrix["dc-12-full"], dict(NOMINAL, rcoreval=1e12))
    return rows


def device_hashes():
    cmp = Path(os.environ["LOCALAPPDATA"]) / "LTspice/lib/cmp"
    result = {}
    for lib, model in (("standard.mos","FDS4435A"),("standard.dio","1N5819")):
        src = read_spice(cmp/lib)
        card = next(line.strip() for line in src.splitlines()
                    if line.lower().startswith(".model "+model.lower()+" "))
        result[model] = dict(library=lib, card_sha256=hashlib.sha256(card.encode()).hexdigest())
    return result


def run_case(exe, run, name, params, loss):
    folder = run/name
    folder.mkdir()
    for file in (STEM+".cir", "bench.inc", "peak_pwm.inc", "losses.inc"):
        shutil.copyfile(run/file, folder/file)
    for file, values in (("case.inc",params),("loss_case.inc",loss)):
        line = " ".join(f"{k}={v:.12g}" for k,v in values.items() if k!="kind")
        trailer = "\n.temp {tamb}" if file=="loss_case.inc" else ""
        (folder/file).write_text(f"* {name}\n.param {line}{trailer}\n",encoding="ascii")
    ini = profile(folder)
    subprocess.run([str(exe),"-b","-Run",STEM+".cir","-ini",ini.name],cwd=folder,
                   env=dict(os.environ,TEMP=str(folder),TMP=str(folder)),timeout=360,check=True)
    log=read_spice(folder/(STEM+".log"))
    faults=re.findall(r"(?im)^.*(?:\bwarning\b|\berror\b|\bfatal\b|\bfail(?:ed|'ed)\b|"
                      r"singular matrix|time\s?step too small).*$",log)
    if faults:
        raise ValueError(name+"\n"+"\n".join(faults))
    values=measurements(log,folder/"bench.inc")
    if not (folder/(STEM+".raw")).stat().st_size:
        raise ValueError("Missing RAW: "+name)
    print(f'{name:24s} {values["vavg"]:.5f} V, {100*values["pout"]/values["pin"]:.3f}% window efficiency',flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    extra=sensitivities()
    matrix=cases()
    parser.add_argument("--case",action="append",choices=[*matrix,*extra])
    parser.add_argument("--jobs",type=int,default=3)
    parser.add_argument("--ltspice")
    args=parser.parse_args()
    exe=find_ltspice(args.ltspice)
    base=ROOT/"build"/"realistic"
    base.mkdir(parents=True,exist_ok=True)
    run=Path(tempfile.mkdtemp(prefix=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ-"),dir=base))
    print("Run directory:",run,flush=True)
    hashes={}
    for file in SOURCE.iterdir():
        if file.suffix in (".cir",".asc",".inc",".asy"):
            shutil.copyfile(file,run/file.name)
            hashes[file.name]=hashlib.sha256(file.read_bytes()).hexdigest()
    ini=profile(run)
    subprocess.run([str(exe),"-ini",str(ini),"-netlist",STEM+".asc"],cwd=run,
                   env=dict(os.environ,TEMP=str(run),TMP=str(run)),timeout=90,check=True)
    net=read_spice(run/(STEM+".net"))
    comp=run/"normalized.net"
    comp.write_text(re.sub(r"(?im)^X§(?=Xreg\s)","",net),encoding="utf-8")
    compare_decks(run/(STEM+".cir"),comp)
    names=args.case or [*matrix,*extra]
    configs={k:(matrix[k],NOMINAL) if k in matrix else extra[k] for k in names}
    manifest=dict(cases={k:matrix[k] for k in names if k in matrix},
                  sensitivity={k:extra[k] for k in names if k in extra},nominal_loss=NOMINAL,
                  devices=device_hashes(),source_sha256=hashes,schematic_equivalence=True)
    (run/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    with ThreadPoolExecutor(max_workers=max(1,args.jobs)) as pool:
        jobs=[pool.submit(run_case,exe,run,k,*cfg) for k,cfg in configs.items()]
        for job in jobs:
            job.result()


if __name__=="__main__":
    main()
