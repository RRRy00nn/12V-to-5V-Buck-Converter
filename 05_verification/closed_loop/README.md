# Closed-loop voltage regulation — milestone review

**The switching model regulated to 5.000 V at all nine tested DC operating points.** Across 10.8–13.2 V input and 20–500 mA nominal load, the largest steady-state ripple was **2.612 mV p-p** against a 50 mV limit. At nominal input and full load, startup peaked at **5.0114 V and 0.5914 A**, down from **8.2558 V and 2.0412 A** in the accepted open-loop baseline. [Controller and compensation design](../../02_architecture/closed_loop_compensation.md) · [Open-loop reference](../verification_results.md)

**The tightest case was 10.8 V at full load.** Applying the load pulled the output to 4.7651 V, giving 15.1 mV of headroom above 4.75 V. The estimated voltage-loop phase margin at this operating point was 47.5°, or 2.5° above the milestone target. Real-component losses, efficiency, tolerances, thermal limits and final design review remain open.

## Test conditions and criteria

LTspice 24.1.9 for Windows executed **23 transients** with the same 100 kHz controller and power-stage model. The matrix comprises nine startup/steady-state cases, three bidirectional load-step cases, two bidirectional input-step cases, six loop-injection cases, two half-amplitude injection checks and one finer-timestep load-step check. Each transient ran for 16 ms. The normal maximum timestep was 50 ns. All 23 logs contain the nine requested scalar measurements and a successful operating-point solution. The native schematic export matched the reference deck, including the shared controller and testbench includes. [Case manifest and source hashes](evidence/manifest.json) · [Schematic export](evidence/schematic-export.txt) · [LTspice logs](evidence/logs)

The project limits are 4.75–5.25 V steady state and ≤50 mV p-p ripple. Additional **engineering targets for this milestone** were startup ≤5.25 V and ≤0.80 A, final entry into 5 V ±1% by 7.5 ms, load-step recovery to ±1% within 2 ms, and estimated phase margin ≥45° with crossover below 12.5 kHz. We also checked the ±5% band through both load-step directions and the input steps. The 0.80 A current-command clamp and these transient targets are simulation design decisions. [All 99 automated checks](evidence/checks.csv)

## Steady-state regulation and conduction mode

The final 1 ms spans 100 switching periods. Each operating point produced 100 gate pulses in this window. The full-load mean output varied by about 2.3 µV across the three input voltages. Such a small simulated DC error reflects ideal unity sensing, integral action and numerical resolution. Component tolerances will determine practical DC accuracy.

| Input | Nominal load | Mode | Measured duty | Ripple, mV p-p | Portion of cycle at zero current |
| ---: | ---: | --- | ---: | ---: | ---: |
| 10.8 V | 20 mA | DCM | 32.97% | 1.826 | 30.9% |
| 10.8 V | 45 mA | CCM | 47.76% | 2.247 | 0% |
| 10.8 V | 500 mA | CCM | 47.82% | 2.234 | 0% |
| 12.0 V | 20 mA | DCM | 28.51% | 1.907 | 33.8% |
| 12.0 V | 45 mA | DCM | 42.76% | 2.432 | 0.7% |
| 12.0 V | 500 mA | CCM | 43.15% | 2.433 | 0% |
| 13.2 V | 20 mA | DCM | 25.14% | 1.969 | 36.0% |
| 13.2 V | 45 mA | DCM | 37.71% | 2.589 | 3.9% |
| 13.2 V | 500 mA | CCM | 39.32% | 2.612 | 0% |

The loads were 250 Ω, 111.11 Ω and 10 Ω. The middle load tests the predicted CCM/DCM transition near half the inductor ripple. At 45 mA and 10.8 V, the measured valley remained 2.99 mA. At 12 V the current reached zero for about 70 ns each period. The detector uses |IL| ≤1 µA, sampled every 10 ns, with at least 30 ns of dwell in every measured cycle for DCM. The diode and switch off-resistances allow small numerical or leakage currents around zero. [DC measurements, startup peaks, gate frequency and drift](evidence/dc.csv)

## Startup

The reference rises from zero to 5 V in 5 ms. The nine startup runs settled within ±1% by 4.958 ms and remained there through the 7.9 ms observation window. The highest voltage was **5.02335 V** at 13.2 V and 20 mA. The highest startup inductor current was **0.59444 A** at 13.2 V and full load. At 12 V and full load, overshoot above the target fell from 3.256 V to 11.4 mV. These startup values come from the LTspice extrema over the complete observation window.

![Startup and switching waveforms at full, light and near-boundary loads](evidence/startup-and-conduction.png)

## Load and input disturbances

The load conductance ramps from 1/250 S to 1/10 S over 5 µs at 8 ms, and returns over 5 µs at 11 ms. The current values below are nominal at 5 V. The simulation uses a resistive load whose instantaneous current follows the output. Recovery is measured from the beginning of each edge to the last re-entry into 4.95–5.05 V. The full switching ripple is included.

| Input | Minimum on load application | Recovery | Maximum on load release | Recovery |
| ---: | ---: | ---: | ---: | ---: |
| 10.8 V | 4.7651 V | 294 µs | 5.2204 V | 430 µs |
| 12.0 V | 4.7930 V | 274 µs | 5.2190 V | 427 µs |
| 13.2 V | 4.8126 V | 274 µs | 5.2179 V | 424 µs |

At low line, the inductor has less voltage available to ramp current after load application. The peak inductor current across the load-step cases was 0.6801 A. On release, the asynchronous stage stops delivering energy and the light load discharges the output capacitor. Reducing the nominal case's maximum timestep from 50 ns to 20 ns changed the worst voltage extrema by less than 0.04 mV and recovery by less than 0.1 µs. [Load-step measurements](evidence/load-steps.csv)

![Measured load application and release waveforms](evidence/load-steps.png)

In two separate runs the input moved **10.8 → 13.2 → 10.8 V**, with 5 µs edges and constant load. The full-load output ranged from **4.99344 to 5.00658 V** across both edges. At light load the range was **4.99523 to 5.00490 V**. Both outputs stayed inside the ±1% recovery band throughout. [Line-step measurements and actual input plateaus](evidence/line-steps.csv) · [Input and output waveforms](evidence/line-steps.png)

## Voltage-loop stability

The testbench adds a coherent multisine perturbation at the voltage-error summing junction after startup. At each tone, let U be the measured injected-voltage phasor and Y the output-voltage phasor. For unity negative feedback and a constant DC reference, E = U − Y, so the return ratio is **L = Y/(U − Y)**. The inner current loop remains closed. This measures the outer-loop response of the switching model at the operating point.

The 12 tones cover 0.5–20 kHz at 3 mV peak per tone. The analyzer interpolates the native samples onto a uniform 100 ns grid for the 12–16 ms window, then extracts the complex FFT coefficient at each exact tone bin. Both that window and the independent 8–12 ms window contain integer numbers of switching and tone periods. The unity crossing is interpolated in gain (dB) versus log frequency, with phase interpolated at the same crossing. The crossover brackets and measured tone data are preserved. [Per-tone return ratio](evidence/loop-tones.csv) · [Crossover brackets and adjacent-window results](evidence/loop-margins.csv)

| Input | 20 mA crossover | 20 mA phase margin | 500 mA crossover | 500 mA phase margin |
| ---: | ---: | ---: | ---: | ---: |
| 10.8 V | 2.92 kHz | 65.9° | 9.17 kHz | 47.5° |
| 12.0 V | 3.08 kHz | 66.2° | 9.21 kHz | 48.1° |
| 13.2 V | 3.20 kHz | 66.7° | 9.25 kHz | 48.6° |

![Measured gain and phase at three lines and two loads](evidence/loop-response.png)

The frequency-domain result is a local estimate from discrete tones. The full-load unity crossings lie between the 9 and 12 kHz samples. At nominal line, halving the injection shifted the light-load estimate by about 54 Hz and 1.9°, and the full-load estimate by about 2 Hz and 0.02°. This gives a measure of amplitude sensitivity, particularly in DCM. Gain margin, response above 20 kHz, and phase margin at the CCM/DCM boundary are unmeasured. Tolerances, sensing delay and real gate-drive delay could reduce the narrowest margin.

The time-domain tests independently show bounded startup and recovery through large DCM–CCM load transitions. They test saturation and soft-start directly. A settling waveform alone cannot establish a numerical phase margin or guarantee stability across all amplitudes, loads and component variations.

## Reproduce and inspect

Use Windows, LTspice 24 and Python 3.11. The existing project virtual environment contains NumPy 2.4.6 and Matplotlib 3.10.8. For a fresh checkout, create a local virtual environment and install the closed-loop requirements. From the project root, run the matrix and pass the newly printed directory to the analyzer.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r scripts\closed_loop_requirements.txt
.\.venv\Scripts\python.exe scripts\run_closed_loop.py --jobs 3
.\.venv\Scripts\python.exe scripts\analyze_closed_loop.py 'build\closed_loop\<printed-run-directory>'
~~~

The simulation runner also accepts repeated `--case` arguments for individual cases and `--ltspice` for a nonstandard executable location. The analyzer requires the complete matrix for milestone verification. The default schematic and deck run the nominal full-load startup case directly in LTspice. Keep the controller symbol, controller model, case and bench includes together. [Schematic](../../04_simulation/closed_loop/buck_closed_loop.asc) · [Reference deck](../../04_simulation/closed_loop/buck_closed_loop.cir) · [Simulation runner](../../scripts/run_closed_loop.py) · [Analysis script](../../scripts/analyze_closed_loop.py)

The reviewed run is `build/closed_loop/20261128T042513Z-ecbqtu5v`. Each case retains its native RAW, simulator log and exact input files there. The portable evidence contains the log text with machine-specific path prefixes removed, numerical tables, plots and time-series CSVs. The steady-state traces span four switching cycles on a 10 ns interpolated grid. Startup envelopes retain the original minimum and maximum inductor current per cycle. Numerical extrema in the results tables use native measurements or full-resolution RAW samples. [Waveform CSVs](evidence/traces)
