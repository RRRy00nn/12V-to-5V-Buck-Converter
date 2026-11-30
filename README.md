# 12 V to 5 V asynchronous buck converter

**Project 02 is complete as a simulation-only engineering portfolio.** At 12 V input and 500 mA nominal load, the 100 kHz asynchronous buck delivered **2.500 W from 2.815 W in LTspice (88.82% efficiency)** against an 80% rated-load target. The final review records PASS for all seven project requirements and retains three FAIL verdicts for the light-load winding-current diagnostic. Hardware qualification is **NOT VERIFIED**. [Final design review and disposition](FINAL_DESIGN_REVIEW.md) · [Original requirements](01_requirements/requirements.md)

| Realistic-model measurement | Result |
| --- | --- |
| Efficiency at 10.8 / 12 / 13.2 V | **89.47 / 88.82 / 88.20%** at 500 mA and **64.55 / 61.02 / 57.45%** at 20 mA. [All nine power measurements](05_verification/realistic/evidence/efficiency.csv) · [Independent LTspice repeat](05_verification/realistic/evidence/efficiency-repeat.csv) · [Repeat provenance](05_verification/realistic/evidence/efficiency-repeat-provenance.csv) |
| Steady-state ripple and startup | Maximum ripple **3.258 mV p-p** against 50 mV. Highest startup output **5.0234 V** and inductor current **0.5954 A** across nine cases. [DC results](05_verification/realistic/evidence/dc.csv) · [Startup and ripple plot](05_verification/realistic/evidence/startup-and-conduction.png) |
| Load and line transients | A 20 ↔ 500 mA load step at 10.8 V reached **4.7668 V** on application and **5.2067 V** on release. Longest recovery to ±1% was **396 µs**. [Load-step data](05_verification/realistic/evidence/load-steps.csv) · [Line-step data](05_verification/realistic/evidence/line-steps.csv) |
| Stability and thermal screen | Lowest measured phase margin **52.45° at 9.11 kHz** (10.8 V, full load, 25 °C). Estimated diode junction temperature **93.9 °C** at 85 °C ambient in the high-line full-load sensitivity. [Loop margins](05_verification/realistic/evidence/loop-margins.csv) · [Device stresses](05_verification/realistic/evidence/stress.csv) · [Thermal estimates](05_verification/realistic/evidence/thermal.csv) |

![Efficiency versus input voltage by load, with a loss breakdown at 12 V](05_verification/realistic/evidence/efficiency.png)

| Milestone | Verification record |
| --- | --- |
| Open-loop baseline | The 12 V, 10 Ω case produced 4.99984 V DC and 2.435 mV p-p ripple. Startup peaked at 8.256 V. [Open-loop report](05_verification/verification_results.md) |
| Closed-loop regulation | Peak-current PWM and 5 ms soft-start reduced the nominal startup peak to 5.011 V and 0.591 A. All 99 checks passed across 23 simulations. [Closed-loop report](05_verification/closed_loop/README.md) |
| Realistic component losses | 28 cases. The inherited checks recorded **96 PASS / 3 FAIL**. All three 20 mA cases missed the near-zero winding-current dwell criterion even though diode conduction stopped during part of each period. All **50** separate loss and numerical checks passed. [Inherited verdicts](05_verification/realistic/evidence/checks.csv) · [Conduction evidence](05_verification/realistic/evidence/diode-mode.csv) · [Loss verdicts](05_verification/realistic/evidence/loss-checks.csv) · [Full report and reproduction](05_verification/realistic/README.md) |

| Design record | Contents |
| --- | --- |
| [Requirements](01_requirements/requirements.md) | Operating envelope, acceptance criteria and milestone coverage |
| [Architecture](02_architecture/architecture.md) | Current paths, devices and model assumptions |
| [Calculations](03_calculations/calculations.md) | Duty, inductance, capacitance and predicted waveforms |
| [Schematic](04_simulation/buck_open_loop.asc) and [SPICE deck](04_simulation/buck_open_loop.cir) | Electrically equivalent LTspice sources |
| [Verification](05_verification/verification_results.md) | Measured results, solver diagnostics and evidence |
| [Open-loop review](06_design_review/design_review.md) and [realistic-model milestone review](06_design_review/realistic_model_review.md) | Historical decisions at each milestone |
| [Compensation](02_architecture/closed_loop_compensation.md) and [closed-loop schematic](04_simulation/closed_loop/buck_closed_loop.asc) | Voltage loop, current-programmed PWM and soft-start |
| [Realistic schematic](04_simulation/realistic/buck_closed_loop.asc) and [component parameters](04_simulation/realistic/MODELS.md) | Lossy power stage, gate-drive implementation, model sources and assumptions |
| [Realistic case manifest](05_verification/realistic/evidence/manifest.json), [simulator logs](05_verification/realistic/evidence/logs) and [exported schematic netlist](05_verification/realistic/evidence/schematic-export.txt) | Reproduction inputs, device and source hashes, simulation measurements and schematic-equivalence evidence |

## Reproduce the nominal open-loop run

Run the commands from this directory in Windows PowerShell. On the original workstation the local virtual environment already contains the plotting dependency. For a fresh checkout, prepare a project-local environment once.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r scripts\requirements.txt
~~~

Run the circuit. Each invocation exports the schematic to a native netlist, compares it against the reference deck, and runs a single transient in a new directory under `build\runs`. To check only the netlist, add `--check-only`. To select a different LTspice installation, pass `--ltspice 'C:\path\to\LTspice.exe'`.

~~~powershell
.\.venv\Scripts\python.exe scripts\run_simulation.py
~~~

Analyze the directory printed by the runner. Replace the sample name below with that directory. Analysis can also be repeated directly on the preserved local run.

~~~powershell
.\.venv\Scripts\python.exe scripts\analyze_results.py 'build\runs\20261128T003612Z-yscwb_c1'
~~~

The analyzer writes `analysis\checks.md`, the final-window CSV, a waveform figure, the equivalence record and portable log and netlist transcripts to the selected run. A failed check returns a nonzero exit code. The reviewed snapshot lives in `05_verification/evidence`. Original simulator outputs and per-run LTspice settings stay under the ignored `build` directory. Allow approximately 110 MB for the ASCII waveform per completed run.

## Verified environment

| Tool | Version or location at the first verified run |
| --- | --- |
| Codex | VS Code agent available, bundled CLI 0.171.0-alpha.13.2 |
| LTspice | Windows executable `E:\LTspice.exe`, file version 24.1.9.1, solver log 24.1.9 |
| Python | 3.11.9, available as `python` |
| Plotting | Matplotlib 3.10.8 in `.venv`, dependency consistency checked with `pip check` |
| Git | 2.56.1.windows.1 |
| VS Code | 1.142.0 x64 |
