# 12 V to 5 V asynchronous buck converter

A simulation-only design for a 100 kHz, 2.5 W DC–DC converter. The first verified LTspice run delivered **4.99984 V DC and 2.435 mV peak-to-peak ripple** into 10 Ω at 12 V input. Applying the fixed duty from startup produced an **8.256 V peak** before settling. Closed-loop work awaits review of this baseline. [Open-loop engineering report](05_verification/verification_results.md)

![LTspice waveforms showing startup overshoot and three steady-state switching cycles](05_verification/evidence/waveforms.png)

| Design record | Contents |
| --- | --- |
| [Requirements](01_requirements/requirements.md) | Operating envelope, acceptance criteria and milestone coverage |
| [Architecture](02_architecture/architecture.md) | Current paths, devices and model assumptions |
| [Calculations](03_calculations/calculations.md) | Duty, inductance, capacitance and predicted waveforms |
| [Schematic](04_simulation/buck_open_loop.asc) and [SPICE deck](04_simulation/buck_open_loop.cir) | Electrically equivalent LTspice sources |
| [Verification](05_verification/verification_results.md) | Measured results, solver diagnostics and evidence |
| [Design review](06_design_review/design_review.md) | Open-loop findings and the approval boundary |

## Reproduce the nominal run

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
