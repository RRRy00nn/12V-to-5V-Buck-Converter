"""Plot the evidence extracted from the switched LTspice models."""

import os

from run_simulation import ROOT
os.environ.setdefault("MPLCONFIGDIR", str(ROOT/"build"/"mplconfig"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


COLORS = {10.8:"#007567",12:"#355d9b",13.2:"#b0531d"}


def plots(dest, dc, steps, tones, margins):
    def traces(name):
        return np.loadtxt(dest/"traces"/(name+".csv"),delimiter=",",skiprows=1).T

    def finish(fig, name):
        for ax in fig.axes:
            ax.spines[["top","right"]].set_visible(False)
            ax.grid(axis="y",alpha=.2)
        fig.savefig(dest/(name+".png"),dpi=150,facecolor="white")
        plt.close(fig)

    fig, axes=plt.subplots(2,2,figsize=(11,6.6),layout="constrained")
    fig.suptitle("Closed-loop startup and steady-state switching",fontweight="bold")
    for vin,col in COLORS.items():
        t,v,lo,hi=traces(f"dc-{vin:g}-full-startup")
        axes[0,0].plot(t*1e3,v,color=col,lw=1.2,label=f"{vin:g} V")
        axes[0,1].plot(t*1e3,hi,color=col,lw=1.2,label=f"{vin:g} V")
    axes[0,0].plot([0,5,7.9],[0,5,5],ls=":",color="black",lw=1,label="Reference")
    axes[0,0].set(title="Full load · output follows the 5 ms ramp",ylabel="Output (V)",xlabel="Time (ms)")
    axes[0,1].set(title="Full load · maximum current per cycle",ylabel="Inductor current (A)",xlabel="Time (ms)")
    axes[0,0].legend(fontsize=8)
    for label,col in (("light","#007567"),("boundary","#9b6113"),("full","#355d9b")):
        key="dc-12-"+label
        row=next(r for r in dc if r["case"]==key)
        t,v,il,_=traces(key)
        desc=f'{row["nominal_mA"]:.0f} mA · {row["mode"]}'
        axes[1,0].plot((t-t[0])*1e6,il*1000,lw=1.4,color=col,label=desc)
        axes[1,1].plot((t-t[0])*1e6,(v-row["vavg"])*1000,lw=1.3,color=col,label=desc)
    axes[1,0].set(title="12 V input · CCM and zero-current dwell",ylabel="Inductor current (mA)",xlabel="Time from 15.950 ms (µs)")
    axes[1,1].set(title="12 V input · output ripple",ylabel="Output − mean (mV)",xlabel="Time from 15.950 ms (µs)")
    axes[1,0].legend(fontsize=8)
    finish(fig,"startup-and-conduction")

    fig,axes=plt.subplots(1,2,figsize=(11,3.8),sharey=True,layout="constrained")
    fig.suptitle("Load-step response across the input range",fontweight="bold")
    for ax,edge,label,event in zip(axes,(.008,.011),("20 → 500 mA","500 → 20 mA"),("apply","release")):
        ax.axhspan(4.95,5.05,color="#899e91",alpha=.16,label="±1% recovery band")
        move=[r for r in steps if r["edge"]==event]
        extent=max(200,max(r["settle_us"] for r in move)*1.28)
        for vin,col in COLORS.items():
            t,v,_,_=traces(f"step-{vin:g}")
            x=(t-edge)*1e6
            keep=(x>=-21)&(x<=extent)
            ax.plot(x[keep],v[keep],color=col,lw=1.3,label=f"{vin:g} V")
        ax.axvline(0,color="#444444",lw=.8,ls=":")
        ax.set(title=label+" nominal · 5 µs edge",xlabel="Time from load command (µs)")
    axes[0].set_ylabel("Output (V)")
    axes[1].legend(fontsize=8)
    finish(fig,"load-steps")

    fig,axes=plt.subplots(2,2,figsize=(10,5),sharex=True,layout="constrained",
                         gridspec_kw={"height_ratios":[1,2]})
    fig.suptitle("Input-line steps at constant load",fontweight="bold")
    for j,(edge,label) in enumerate(((.008,"10.8 → 13.2 V"),(.011,"13.2 → 10.8 V"))):
        for load,color,legend in (("light","#007567","20 mA nominal"),("full","#355d9b","500 mA nominal")):
            t,v,_,_,vin=traces("line-step-"+load)
            x=(t-edge)*1e6
            keep=(x>=-20)&(x<=250)
            if load=="light":
                axes[0,j].plot(x[keep],vin[keep],color="#383e43")
            axes[1,j].plot(x[keep],(v[keep]-5)*1000,color=color,lw=1.2,label=legend)
        axes[0,j].set_title(label)
        axes[1,j].set_xlabel("Time from input command (µs)")
    axes[0,0].set_ylabel("Input (V)")
    axes[1,0].set_ylabel("Output − 5 V (mV)")
    axes[1,1].legend(fontsize=8)
    finish(fig,"line-steps")

    fig,axes=plt.subplots(2,1,figsize=(8.8,6.6),sharex=True,layout="constrained")
    fig.suptitle("Voltage-loop return ratio from switching-model injection",fontweight="bold")
    for margin in margins:
        if margin["case"].endswith("half"):
            continue
        rows=[r for r in tones if r["case"]==margin["case"]]
        vin=margin["vin_V"]
        light=margin["rload_ohm"]==250
        style="--" if light else "-"
        for ax,y in zip(axes,("gain_dB","phase_deg")):
            ax.semilogx([r["freq_Hz"]/1000 for r in rows],[r[y] for r in rows],ls=style,
                        marker=".",color=COLORS[vin],lw=1.35,label=f'{vin:g} V · {20 if light else 500} mA')
        axes[0].plot(margin["fc_Hz"]/1000,0,"o",mfc="white",mec=COLORS[vin],ms=5)
    axes[0].axhline(0,color="#444444",lw=.9)
    axes[0].set(ylabel="Gain (dB)")
    axes[1].axhline(-135,color="#555555",lw=.8,ls=":")
    axes[1].set(ylabel="Phase (degrees)",xlabel="Injection frequency (kHz)",xticks=[.5,1,2,5,10,20],
                xticklabels=["0.5","1","2","5","10","20"])
    axes[0].legend(ncol=2,fontsize=8)
    finish(fig,"loop-response")
