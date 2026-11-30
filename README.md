# 12 V to 5 V asynchronous buck converter

A simulation-only design for a 100 kHz, 2.5 W DC–DC converter. At 12 V input and 500 mA nominal load, the realistic LTspice model delivers **2.500 W from 2.815 W, or 88.82% efficiency**, against an 80% target. At 20 mA the same circuit reaches **61.02%**. The realistic-model milestone is ready for engineering review. [Efficiency report](05_verification/realistic/README.md) · [Design review](06_design_review/realistic_model_review.md)

![Efficiency versus input voltage by load, with a loss breakdown at 12 V](05_verification/realistic/evidence/efficiency.png)

| Milestone | Verification record |
| --- | --- |
| Open-loop baseline | The 12 V, 10 Ω case produced 4.99984 V DC and 2.435 mV p-p ripple. Startup peaked at 8.256 V. [Open-loop report](05_verification/verification_results.md) |
| Closed-loop regulation | Peak-current PWM and 5 ms soft-start reduced the nominal startup peak to 5.011 V and 0.591 A. All 99 checks passed across 23 simulations. [Closed-loop report](05_verification/closed_loop/README.md) |
| Realistic component losses | Full-load efficiency was 88.20–89.47% across the input range. All 50 loss checks passed. Three of 99 inherited regulation checks flagged the light-load zero-current dwell criterion. The report contains the waveforms and diagnosis. [Realistic-model results and reproduction](05_verification/realistic/README.md) |

| Design record | Contents |
| --- | --- |
| [Requirements](01_requirements/requirements.md) | Operating envelope, acceptance criteria and milestone coverage |
| [Architecture](02_architecture/architecture.md) | Current paths, devices and model assumptions |
| [Calculations](03_calculations/calculations.md) | Duty, inductance, capacitance and predicted waveforms |
| [Schematic](04_simulation/buck_open_loop.asc) and [SPICE deck](04_simulation/buck_open_loop.cir) | Electrically equivalent LTspice sources |
| [Verification](05_verification/verification_results.md) | Measured results, solver diagnostics and evidence |
| [Design review](06_design_review/design_review.md) | Open-loop findings and the approval boundary |
| [Compensation](02_architecture/closed_loop_compensation.md) and [closed-loop schematic](04_simulation/closed_loop/buck_closed_loop.asc) | Voltage loop, current-programmed PWM and soft-start |
| [Realistic schematic](04_simulation/realistic/buck_closed_loop.asc) and [component parameters](04_simulation/realistic/MODELS.md) | Lossy power stage, gate-drive implementation, model sources and assumptions |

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
