"""Measure the closed-loop switching RAW files and create the review evidence."""

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil

import numpy as np

from run_closed_loop import STEM, cases
from run_simulation import ROOT, measurements, read_spice


def load_raw(path):
    # LTspice 24 native transient, UTF-16LE header and interleaved little-endian doubles.
    with path.open("rb") as f:
        header = f.read(8192)
    marker = "Binary:\n".encode("utf-16-le")
    offset = header.index(marker) + len(marker)
    header = header[:offset].decode("utf-16-le")
    flags = re.search(r"(?m)^Flags: (.*)$", header)[1].split()
    if "double" not in flags or "FastAccess" in flags or "Transient Analysis" not in header:
        raise ValueError(f"Unexpected simulator RAW format in {path}")
    names = [row.split()[1].lower() for row in
             header.split("Variables:\n")[1].split("Binary:")[0].splitlines()]
    count = int(re.search(r"No. Points:\s*(\d+)", header)[1])
    data = np.memmap(path, dtype="<f8", mode="r", offset=offset).reshape(count, len(names))
    time = data[:, 0]
    if time[0] != 0 or abs(time[-1]-0.016) > 1e-12 or np.any(np.diff(time) < 0):
        raise ValueError("Incomplete or unordered transient")
    return {key: data[:, names.index(key)] for key in ("time", "v(in)", "v(out)", "i(l1)", "v(gate)", "v(inj)")}


def sample(raw, key, times):
    return np.interp(times, raw["time"], raw[key])


def block(raw, start, stop):
    t = raw["time"]
    return slice(np.searchsorted(t, start), np.searchsorted(t, stop, side="right"))


def recovery(t, v, start):
    """Time from event to final entry into 5 V ±1%, using raw switching samples."""
    outside = np.flatnonzero(abs(v-5) > 0.05)
    if not len(outside):
        return 0.
    i = outside[-1]
    if i == len(t)-1:
        return float("inf")
    edge = 4.95 if v[i] < 5 else 5.05
    return t[i] + (edge-v[i])*(t[i+1]-t[i])/(v[i+1]-v[i]) - start


def dc_result(name, cfg, raw, m):
    t = raw["time"]
    span = block(raw, .015, .016)
    tsteady = t[span]
    pulses = raw["v(gate)"][span]
    rise = np.flatnonzero((pulses[:-1] < .5) & (pulses[1:] >= .5))
    cross = tsteady[rise]+(.5-pulses[rise])*np.diff(tsteady)[rise]/np.diff(pulses)[rise]
    freq = (len(cross)-1)/(cross[-1]-cross[0]) if len(cross)>1 else 0.
    grid = .015 + (np.arange(100_000)+.5)*1e-8
    current = sample(raw, "i(l1)", grid).reshape(100, 1000)
    near_zero = np.mean(abs(current) <= 1e-6, axis=1)
    mode = "CCM" if m["ilmin"]>1e-6 else ("DCM" if near_zero.min()>=.003 else "boundary")
    cycle_avg = sample(raw, "v(out)", grid).reshape(100, 1000).mean(axis=1)
    drift_uv = 1e6*abs(cycle_avg[:50].mean() - cycle_avg[50:].mean())
    start = block(raw, 0, .0079)
    return dict(case=name, vin_V=cfg["line"], nominal_mA=5000/cfg["rbase"], mode=mode,
                **m, zero_dwell_pct=100*near_zero.mean(),
                duty_pct=100*np.trapezoid(pulses,tsteady)/(tsteady[-1]-tsteady[0]),
                freq_kHz=freq/1e3, pulse_count=len(cross), mean_drift_uV=drift_uv,
                ripple_crosscheck_uV=1e6*abs(np.ptp(raw["v(out)"][span])-m["vpp"]),
                startup_settle_ms=1e3*recovery(t[start],raw["v(out)"][start],0))


def step_results(name, cfg, raw):
    for label, start, stop in (("apply", .008, .011), ("release", .011, .016)):
        span = block(raw,start,stop)
        t, v, i = (raw[k][span] for k in ("time","v(out)","i(l1)"))
        yield dict(case=name, vin_V=cfg["line"], edge=label, vmin_V=v.min(), vmax_V=v.max(),
                   peak_i_A=i.max(), settle_us=1e6*recovery(t,v,start),
                   end_avg_V=sample(raw, "v(out)", stop-.0002+(np.arange(4000)+.5)*50e-9).mean())


def loop_response(raw, freqs, start):
    duration = .004
    grid = start + np.arange(40_000)*1e-7
    out, inj = (np.fft.rfft(sample(raw,key,grid))/len(grid)*2 for key in ("v(out)","v(inj)"))
    k = np.rint(freqs*duration).astype(int)
    loop = out[k]/(inj[k]-out[k])
    return 20*np.log10(abs(loop)), np.rad2deg(np.unwrap(np.angle(loop))), abs(inj[k])


def crossover(freqs, gain, phase):
    idx = np.flatnonzero((gain[:-1]>=0) & (gain[1:]<0))
    if len(idx)!=1 or gain[0]<=0 or np.any(gain[idx[0]+1:]>=0):
        raise ValueError("Unity gain is not bracketed by a single measured downward crossing")
    i = idx[0]
    weight = gain[i]/(gain[i]-gain[i+1])
    fc = freqs[i]*(freqs[i+1]/freqs[i])**weight
    margin = 180 + phase[i] + weight*(phase[i+1]-phase[i])
    return fc, margin, i


def save_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)


def capture_trace(raw, times):
    return np.column_stack([times]+[sample(raw,k,times) for k in ("v(out)","i(l1)","v(gate)")])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="complete matrix directory printed by run_closed_loop.py")
    args = parser.parse_args()
    run = args.run.resolve()
    dest = run/"analysis"
    for d in ("logs","traces"):
        (dest/d).mkdir(exist_ok=True,parents=True)
    manifest = json.loads((run/"manifest.json").read_text())
    if manifest["cases"] != cases() or not manifest["schematic_equivalence"]:
        raise ValueError("A complete, equivalence-checked milestone matrix is required")
    for filename, value in manifest["source_sha256"].items():
        if hashlib.sha256((run/filename).read_bytes()).hexdigest()!=value:
            raise ValueError(f"Source hash mismatch: {filename}")
    freqs = np.array([int(f) for f in re.findall(r"sin\(2\*pi\*(\d+)\*time", read_spice(run/"bench.inc"))])
    dc, steps, line_steps, tones, margins, checks = [], [], [], [], [], []

    def check(case, label, ok):
        checks.append(dict(case=case, check=label, result="PASS" if ok else "FAIL"))

    for name, cfg in manifest["cases"].items():
        folder = run/name
        for f in (STEM+".cir", "peak_pwm.inc", "bench.inc"):
            if (folder/f).read_bytes() != (run/f).read_bytes():
                raise ValueError(f"Deck mismatch in {name}: {f}")
        raw = load_raw(folder/(STEM+".raw"))
        log = read_spice(folder/(STEM+".log")).replace("\r\n","\n")
        (dest/"logs"/(name+".txt")).write_text(log.replace(str(folder)+os.sep,""),
                                               encoding="utf-8",newline="\n")
        m = measurements(log, folder/"bench.inc")
        if cfg["kind"]=="dc":
            row = dc_result(name,cfg,raw,m)
            dc.append(row)
            check(name,"output within 4.75–5.25 V over final millisecond", m["vmin"]>=4.75 and m["vmax"]<=5.25)
            check(name,"output ripple <=50 mV", m["vpp"]<=.05)
            check(name,"100 pulses and 100 kHz within 0.1%", row["pulse_count"]==100 and abs(row["freq_kHz"]-100)<=.1)
            check(name,"settled mean and RAW ripple agreement", row["mean_drift_uV"]<1000 and row["ripple_crosscheck_uV"]<5)
            check(name,"startup <=5.25 V, <=0.80 A and settled by 7.5 ms",
                  m["startup_vmax"]<=5.25 and m["startup_ipk"]<=.8 and row["startup_settle_ms"]<=7.5)
            if name.endswith(("light","full")):
                check(name,"expected CCM or DCM",row["mode"]==("DCM" if name.endswith("light") else "CCM"))
            times=.01595+np.arange(4001)*1e-8
            trace=capture_trace(raw,times)
            if name.endswith("full"):
                # Keep true current extrema in each 10 us bin for the startup envelope.
                edges=np.searchsorted(raw["time"],np.arange(0,791)*1e-5)
                centers=(np.arange(len(edges)-1)+.5)*1e-5
                bins=list(zip(edges,edges[1:]))
                overview=np.column_stack((centers,sample(raw,"v(out)",centers),
                                          [raw["i(l1)"][a:b].min() for a,b in bins],
                                          [raw["i(l1)"][a:b].max() for a,b in bins]))
                np.savetxt(dest/"traces"/(name+"-startup.csv"),overview,delimiter=",",fmt="%.10g",
                           header="time_s,out_V,il_min_A,il_max_A",comments="")
        elif cfg["kind"] in ("step","refinement"):
            for row in step_results(name,cfg,raw):
                steps.append(row)
                check(name+" "+row["edge"],"recovery to 5 V +/-1% within 2 ms and peak <=0.80 A",
                      row["settle_us"]<=2000 and row["peak_i_A"]<=.8 and abs(row["end_avg_V"]-5)<.05)
                check(name+" "+row["edge"],"load excursion within 4.75–5.25 V",row["vmin_V"]>=4.75 and row["vmax_V"]<=5.25)
            times=np.concatenate([edge+np.arange(-20,2001)*1e-6 for edge in (.008,.011)])
            trace=capture_trace(raw,times)
        elif cfg["kind"]=="line-step":
            for row,target in zip(step_results(name,cfg,raw),(13.2,10.8)):
                row["edge"]="rise" if row["edge"]=="apply" else "fall"
                row["nominal_mA"]=5000/cfg["rbase"]
                when=.0109 if row["edge"]=="rise" else .0159
                row["measured_plateau_V"]=float(sample(raw,"v(in)",when))
                line_steps.append(row)
                check(name+" "+row["edge"],"input reaches plateau and output stays within +/-5%",
                      abs(row["measured_plateau_V"]-target)<1e-6 and row["vmin_V"]>=4.75 and row["vmax_V"]<=5.25)
            times=np.concatenate([edge+np.arange(-100,2501)*.2e-6 for edge in (.008,.011)])
            trace=np.column_stack((capture_trace(raw,times),sample(raw,"v(in)",times)))
            np.savetxt(dest/"traces"/(name+".csv"),trace,delimiter=",",fmt="%.10g",
                       header="time_s,out_V,il_A,gate_V,input_V",comments="")
            continue
        else:
            gain, phase, amp = loop_response(raw,freqs,.012)
            old_gain, old_phase, _ = loop_response(raw,freqs,.008)
            fc, pm, i = crossover(freqs,gain,phase)
            old_fc, old_pm, _ = crossover(freqs,old_gain,old_phase)
            margins.append(dict(case=name,vin_V=cfg["line"],rload_ohm=cfg["rbase"],tone_mV=cfg["ainj"]*1000,
                                fc_Hz=fc, phase_margin_deg=pm, bracket_low_Hz=freqs[i],bracket_high_Hz=freqs[i+1],
                                previous_fc_Hz=old_fc, previous_margin_deg=old_pm))
            for f,g,p,a in zip(freqs,gain,phase,amp):
                tones.append(dict(case=name,freq_Hz=f,gain_dB=g,phase_deg=p,injected_mV=a*1000))
            check(name,"bracketed crossover below 12.5 kHz and estimated margin >=45 deg",fc<12500 and pm>=45)
            check(name,"adjacent coherent windows agree",abs(fc/old_fc-1)<.1 and abs(pm-old_pm)<5)
            check(name,"injection at each tone within 1% of requested amplitude",np.all(abs(amp/cfg["ainj"]-1)<.01))
            continue
        np.savetxt(dest/"traces"/(name+".csv"),trace,delimiter=",",fmt="%.10g",
                   header="time_s,out_V,il_A,gate_V",comments="")

    for label in ("light","full"):
        pair=[next(m for m in margins if m["case"]=="loop-12-"+label+suffix) for suffix in ("","-half")]
        a,b=pair
        check("12 V "+label,"half-amplitude crossover within 10% and margin within 5 deg",
              abs(a["fc_Hz"]/b["fc_Hz"]-1)<.1 and abs(a["phase_margin_deg"]-b["phase_margin_deg"])<5)
    for edge in ("apply","release"):
        a,b=[next(r for r in steps if r["edge"]==edge and r["case"]==name) for name in ("step-12","step-12-fine")]
        check("12 V "+edge,"20 ns refinement within 10 mV extrema and 25 us recovery",
              max(abs(a[k]-b[k]) for k in ("vmin_V","vmax_V"))<.01 and abs(a["settle_us"]-b["settle_us"])<25)
    for filename,rows in (("dc.csv",dc),("load-steps.csv",steps),("line-steps.csv",line_steps),("loop-tones.csv",tones),
                          ("loop-margins.csv",margins),("checks.csv",checks)):
        save_csv(dest/filename,rows)
    shutil.copyfile(run/"manifest.json",dest/"manifest.json")
    native=read_spice(run/(STEM+".net")).replace(str(run)+os.sep,"").replace("\r\n","\n")
    (dest/"schematic-export.txt").write_text(native,encoding="utf-8",newline="\n")
    from plot_closed_loop import plots
    plots(dest,dc,steps,tones,margins)
    print(f"{sum(c['result']=='PASS' for c in checks)} / {len(checks)} checks passed. Evidence: {dest}")
    for c in checks:
        if c["result"]!="PASS":
            print(c)
    if any(c["result"]!="PASS" for c in checks):
        raise SystemExit(1)


if __name__=="__main__":
    main()
