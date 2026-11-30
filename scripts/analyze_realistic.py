"""Reapply baseline checks and audit realistic power, losses and component stresses."""

import argparse
import csv
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import numpy as np

from analyze_closed_loop import save_csv
from run_realistic import NOMINAL, STEM, cases, sensitivities
from run_simulation import ROOT, measurements, read_spice


def raw_columns(path):
    with path.open("rb") as handle:
        data=handle.read(8192)
    marker="Binary:\n".encode("utf-16-le")
    offset=data.index(marker)+len(marker)
    header=data[:offset].decode("utf-16-le")
    if "real double forward nocompression" not in header:
        raise ValueError("Expected uncompressed LTspice double-precision transient")
    names=[row.split()[1].lower() for row in header.split("Variables:\n")[1].split("Binary:")[0].splitlines()]
    data=np.memmap(path,dtype="<f8",mode="r",offset=offset).reshape(-1,len(names))
    return {k:data[:,i] for i,k in enumerate(names)}


def average_power(raw,start,end):
    t=raw["time"]
    cut=slice(np.searchsorted(t,start,side="right"),np.searchsorted(t,end))
    times=np.r_[start,t[cut],end]

    def signal(key):
        x=raw[key]
        return np.r_[np.interp(start,t,x),x[cut],np.interp(end,t,x)]

    pin=-signal("v(in)")*signal("i(vin)")
    pout=signal("v(out)")*(signal("i(rload)")+signal("i(bload)"))
    return np.trapezoid(pin,times)/(end-start),np.trapezoid(pout,times)/(end-start)


def mode_evidence(raw):
    # Examine all 100 steady cycles. Exclude switching edges and driver's turn-off delay.
    phase=(np.arange(1000)+.5)*1e-8
    times=.015+np.arange(100)[:,None]*1e-5+phase

    def at(key):
        return np.interp(times,raw["time"],raw[key])

    gate=at("v(gate)")
    last_on=np.max(np.where(gate>.5,phase,0),axis=1)
    interior=(phase>last_on[:,None]+.3e-6)&(phase<9.9e-6)
    off=(at("v(in)")-at("v(mg)")<.65)&(at("v(sw)")>.05)&interior
    fraction=off.mean(axis=1)
    return 100*fraction.mean(),100*fraction.min()


def thermal_row(name,m,ambient):
    # Screening with specified package/fixture or explicitly selected illustrative resistance.
    return dict(case=name,ambient_C=ambient,
                mos_J_50KperW_C=ambient+50*m["pmos"],
                diode_J_100KperW_C=ambient+100*m["pdio"],
                driver_J_149p5KperW_C=ambient+149.5*(m["parms"]+m["pdrv_bias"]),
                winding_rise_proxy_C=(m["pcu"]+m["pcore"])*20/(.8**2*.487))


def charts(dest,rows):
    os.environ.setdefault("MPLCONFIGDIR",str(ROOT/"build"/"mplconfig"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colors=("#276678","#ad5134","#407b54")
    fig,axes=plt.subplots(1,2,figsize=(12,4.7),layout="constrained")
    for label,color in zip(("full","boundary","light"),colors):
        series=[r for r in rows if r["case"].startswith("dc-") and r["case"].endswith(label)]
        axes[0].plot([r["vin_V"] for r in series],[r["eff_pct"] for r in series],marker="o",
                     color=color,label=f'{series[0]["load_mA"]:.0f} mA')
    axes[0].axhline(80,color="#303030",linestyle=":",label="80% reference")
    axes[0].set(xlabel="Input (V)",ylabel="Conversion efficiency (%)",xticks=[10.8,12,13.2],
                title="Power measured over 100 cycles")
    axes[0].legend(ncol=2,fontsize=8)
    labels=["Inductor copper","Freewheel diode","Gate drive¹","Core proxy","Controller bias","Current sense",
            "MOS on + switching","Output cap."]
    for i,load in enumerate(("full","light")):
        r=next(x for x in rows if x["case"]=="dc-12-"+load)
        values=[r["pcu"],r["pdio"],r["parms"]+r["pgext"]+r["pgint"]+r["pdrv_bias"],
                r["pcore"],r["pctrl"],r["pshunt"],r["pmos"]-r["pgint"],r["pesr"]+r["pleak"]]
        axes[1].barh(np.arange(len(labels))+(i-.5)*.38,np.array(values)*1000,height=.35,
                     color=colors[i],label=load.capitalize()+" load")
    axes[1].set(yticks=np.arange(len(labels)),yticklabels=labels,xlabel="Dissipation (mW)",
                title="Where input power is lost at 12 V")
    axes[1].invert_yaxis()
    axes[1].legend(fontsize=8)
    fig.suptitle("Asynchronous buck efficiency and loss budget",fontweight="bold")
    fig.text(.01,-.035,"¹ Includes driver bias, pull stages, external and internal gate resistance.",fontsize=8)
    fig.savefig(dest/"efficiency.png",dpi=150,bbox_inches="tight")
    plt.close(fig)
    fig,axes=plt.subplots(2,1,figsize=(8,5.4),sharex=True,layout="constrained")
    for label,color in zip(("light","full"),colors):
        data=np.genfromtxt(dest/f"switching-12-{label}.csv",delimiter=",",names=True)
        t=(data["time_s"]-.01597)*1e6
        axes[0].plot(t,data["sw_V"],color=color,label=label.capitalize(),lw=1)
        axes[1].plot(t,data["il_A"]*1000,color=color,label=label.capitalize(),lw=1)
    axes[0].set(ylabel="Switch node (V)",title="12 V · final three switching periods")
    axes[1].set(ylabel="Inductor current (mA)",xlabel="Time from 15.970 ms (µs)")
    axes[0].legend()
    for ax in axes:
        ax.grid(axis="y",alpha=.2)
    fig.savefig(dest/"switching.png",dpi=150)
    plt.close(fig)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    args=parser.parse_args()
    run=args.run.resolve()
    manifest=json.loads((run/"manifest.json").read_text())
    matrix=cases()
    if manifest["cases"]!=matrix or set(manifest["sensitivity"])!=set(sensitivities()):
        raise ValueError("A complete matrix and all sensitivity runs are required")
    # Execute the original 99 checks verbatim, including its ideal-diode dwell detector.
    prior=subprocess.run([sys.executable,str(ROOT/"scripts/analyze_closed_loop.py"),str(run)],
                         stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    print(prior.stdout,end="")
    dest=run/"analysis"
    if prior.returncode not in (0,1) or not re.search(r"(?m)^\d+ / 99 checks passed\.",prior.stdout):
        raise ValueError("Baseline analysis did not finish")
    with (dest/"checks.csv").open(encoding="utf-8") as f:
        inherited=list(csv.DictReader(f))
    if len(inherited)!=99:
        raise ValueError("Incomplete inherited checks")
    rows,stresses,thermal,modes,checks=[],[],[],[],[]
    def check(name,criterion,ok):
        checks.append(dict(case=name,criterion=criterion,result="PASS" if ok else "FAIL"))

    for name,(cfg,loss) in {**{k:(v,NOMINAL) for k,v in matrix.items()},**sensitivities()}.items():
        folder=run/name
        log=read_spice(folder/(STEM+".log")).replace("\r\n","\n").replace(str(folder)+os.sep,"")
        libdir=str(Path(os.environ["LOCALAPPDATA"])/"LTspice/lib/cmp")+os.sep
        (dest/"logs"/(name+".txt")).write_text(log.replace(libdir,"LTspice/lib/cmp/"),encoding="utf-8",newline="\n")
        m=measurements(log,folder/"bench.inc")
        for key,values in (("case.inc",cfg),("loss_case.inc",loss)):
            line=next(s for s in (folder/key).read_text().splitlines() if s.startswith(".param "))
            actual=dict(field.split("=") for field in line.split()[1:])
            for k,v in values.items():
                if k!="kind" and not np.isclose(float(actual[k]),v,atol=1e-15,rtol=1e-10):
                    raise ValueError(f"Unexpected {k} in {name}")
        if (folder/"losses.inc").read_bytes()!=(run/"losses.inc").read_bytes():
            raise ValueError(f"Loss network changed in {name}")
        stresses.append(dict(case=name,**{k:m[k] for k in ("vds_pk","vgs_pk","vr_pk","id_pk","if_pk",
                                      "ig_pk","il_pk","ilrms","icrms","idiode_avg")}))
        if cfg["kind"]!="dc":
            continue
        raw=raw_columns(folder/(STEM+".raw"))
        pin,pout=average_power(raw,.015,.016)
        a,b=average_power(raw,.015,.0155)
        c,d=average_power(raw,.0155,.016)
        parts=("pmos","pdio","pcu","pcore","pesr","pleak","pshunt","parms","pgext","pdrv_bias","pctrl")
        residual=m["pin"]-m["pout"]-sum(m[k] for k in parts)
        result=dict(case=name,vin_V=cfg["line"],load_mA=5000/cfg["rbase"],temp_C=loss["tamb"],
                    pin=m["pin"],pout=m["pout"],eff_pct=100*m["pout"]/m["pin"],
                    loss_W=m["pin"]-m["pout"],**{k:m[k] for k in parts},
                    pmos_on=m["pmos_on"],pgint=m["pgint"],pmos_switch_residual=m["pmos"]-m["pmos_on"]-m["pgint"],
                    equivalent_gate_nC=m["qgate_iavg"]*1e4,balance_mW=1000*residual,
                    raw_pin_W=pin,raw_pout_W=pout,half_window_eff_delta_pp=100*abs(b/a-d/c))
        rows.append(result)
        thermal.append(thermal_row(name,m,loss["tamb"]))
        check(name,"source and load power agree with independent RAW integration within 0.5 mW",
              max(abs(m["pin"]-pin),abs(m["pout"]-pout))<.0005)
        check(name,"loss budget closes within 1 mW",abs(residual)<.001)
        check(name,"two complete 50-cycle windows agree within 0.15 percentage point",
              result["half_window_eff_delta_pp"]<.15)
        if cfg["rbase"]==10:
            check(name,"full-load efficiency >=80%",result["eff_pct"]>=80)
        off,minimum=mode_evidence(raw)
        modes.append(dict(case=name,il_min_A=m["ilmin"],il_max_A=m["ilmax"],both_off_pct=off,
                          min_each_cycle_pct=minimum,diode_avg_A=m["idiode_avg"]))
        if name in ("dc-12-full","dc-12-light"):
            grid=.01597+np.arange(6001)*5e-9
            keys=["v(out)","v(sw)","v(gate)","v(mg)","i(l1)","i(d1)","id(m1)","ig(m1)","i(vin)"]
            values=np.column_stack([grid]+[np.interp(grid,raw["time"],raw[k]) for k in keys])
            np.savetxt(dest/("switching-"+name[3:]+".csv"),values,fmt="%.10g",delimiter=",",
                       header="time_s,out_V,sw_V,logic_V,gate_V,il_A,diode_A,drain_A,gate_A,source_A",comments="")

    for label in ("light","full"):
        x,y=[next(r for r in rows if r["case"]==prefix+label) for prefix in ("precision-","dc-12-")]
        check(label,"10 ns and 50 ns runs agree within 0.15 efficiency percentage point",
              abs(x["eff_pct"]-y["eff_pct"])<.15)
    for filename,data in (("efficiency.csv",rows),("thermal.csv",thermal),("stress.csv",stresses),
                          ("diode-mode.csv",modes),("loss-checks.csv",checks)):
        save_csv(dest/filename,data)
    charts(dest,rows)
    failed=[c for c in inherited+checks if c["result"]=="FAIL"]
    print(f"{len(inherited)} inherited checks, {len(checks)} loss checks, {len(failed)} open results. {dest}")
    if failed:
        raise SystemExit(1)


if __name__=="__main__":
    main()
