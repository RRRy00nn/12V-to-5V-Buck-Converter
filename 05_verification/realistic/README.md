# Efficiency and realistic-model verification

**At 12 V input and 500 mA nominal load, the simulated converter delivered 2.5000 W from 2.8146 W. Efficiency was 88.82%, exceeding the 80% rated-load target by 8.82 percentage points.** Full-load efficiency passed at both input endpoints. Light-load efficiency fell to 57.45–64.55% because the controller and gate driver continue operating at 100 kHz while the load consumes only 100 mW. [Project acceptance criteria, R6](../../01_requirements/requirements.md) · [Engineering review](../../06_design_review/realistic_model_review.md)

## Input and output power

All nine points below are unperturbed, fixed-resistance loads at 25 °C. Each row averages the instantaneous source and load powers over the final 100 complete switching cycles. Input power includes the PMOS drive, driver bias and controller allowance. The 45 mA cases probe the region around the conduction-mode boundary.

| Input | Nominal load | Input power | Load power | Efficiency |
| ---: | ---: | ---: | ---: | ---: |
| 10.8 V | 20 mA | 0.15491 W | 0.10000 W | 64.55% |
| 12.0 V | 20 mA | 0.16387 W | 0.10000 W | 61.02% |
| 13.2 V | 20 mA | 0.17407 W | 0.10000 W | 57.45% |
| 10.8 V | 45 mA | 0.29075 W | 0.22500 W | 77.39% |
| 12.0 V | 45 mA | 0.30161 W | 0.22500 W | 74.60% |
| 13.2 V | 45 mA | 0.31205 W | 0.22500 W | 72.10% |
| 10.8 V | 500 mA | 2.79421 W | 2.50000 W | 89.47% |
| 12.0 V | 500 mA | 2.81463 W | 2.50000 W | 88.82% |
| 13.2 V | 500 mA | 2.83448 W | 2.50000 W | 88.20% |

The existing requirement applies at rated nominal load. All six 20 and 45 mA points fall below 80%. Increasing the input voltage increases the gate swing and the power drawn by a given bias current. At full load the off interval also lengthens, increasing diode dissipation. [Unrounded powers, loss components and window comparisons](evidence/efficiency.csv)

![Efficiency curves for all three loads and loss contributions at 12 V](evidence/efficiency.png)

## Where the power goes

| 12 V loss contribution | 500 mA | 20 mA |
| --- | ---: | ---: |
| Inductor winding DCR | 122.087 mW | 0.400 mW |
| Diode terminal power | 100.392 mW | 2.873 mW |
| Driver pull stages + external gate resistor | 27.334 mW | 26.464 mW |
| PMOS internal gate resistance | 6.987 mW | 6.764 mW |
| PMOS fully-on drain conduction estimate | 2.110 mW | 0.006 mW |
| PMOS remaining transition and off-state loss estimate | 11.036 mW | 0.793 mW |
| Driver bias and crossover allowance | 8.422 mW | 6.548 mW |
| Controller and sensing electronics allowance | 12.000 mW | 12.000 mW |
| Current-sense shunt | 12.539 mW | 0.041 mW |
| Magnetic AC-loss allowance | 11.479 mW | 7.736 mW |
| Capacitor ESR + leakage | 0.252 mW | 0.245 mW |
| **Total from input minus load** | **314.635 mW** | **63.870 mW** |

Winding copper and freewheeling account for 70.7% of nominal full-load loss. At 20 mA, an 80% target would allow just **25 mW** total loss. Driving the gate and supplying the driver already consumes **39.78 mW**, including the internal gate resistance. The controller adds **12.00 mW**. The equivalent measured gate charge was 29.28 nC at light load and 28.51 nC at full load. Gate charge is obtained from half the integrated absolute gate current per cycle. The loss ledger uses measured terminal powers and counts each component once. [Device data, energy boundary and partition equations](../../04_simulation/realistic/MODELS.md)

## Startup, ripple and regulation

All nine DC cases reached 5.000 V to the displayed millivolt. Across the nine starts, the highest output was **5.0234 V**, the largest startup inductor current was **0.5954 A**, and final entry into 5 V ±1% occurred by **4.961 ms**. At 12 V and full load the realistic model reached 5.0110 V and 0.5920 A during startup. The passing closed-loop baseline reached 5.0114 V and 0.5914 A under the same condition. Maximum steady-state ripple increased from 2.612 to **3.258 mV p-p**, still below 50 mV. [DC measurements](evidence/dc.csv) · [Startup and ripple plot](evidence/startup-and-conduction.png)

The resistive load changes between 250 Ω and 10 Ω with a 5 µs edge. Recovery is measured from the start of the disturbance to final entry into 4.95–5.05 V, including switching ripple.

| Input | Load application minimum | Recovery | Load release maximum | Recovery |
| ---: | ---: | ---: | ---: | ---: |
| 10.8 V | 4.7668 V | 293 µs | 5.2067 V | 396 µs |
| 12.0 V | 4.7934 V | 280 µs | 5.2054 V | 393 µs |
| 13.2 V | 4.8140 V | 282 µs | 5.2043 V | 391 µs |

Low-line load application leaves only **16.8 mV** above the 4.75 V lower boundary. In the separate 10.8 ↔ 13.2 V input-step tests, the full-load output remained within **4.9931–5.0071 V** and the light-load output within **4.9941–5.0061 V** (bounds rounded outward). [Load-step data](evidence/load-steps.csv) · [Load-step plot](evidence/load-steps.png) · [Input-step data](evidence/line-steps.csv)

## Loop response

The same closed-loop multisine test perturbed the voltage-error summing junction with 12 coherent tones from 0.5 to 20 kHz. The analyzer measured the return ratio Y/(U − Y) from output Y and injected voltage U. The estimates below interpolate between measured tones that bracket unity gain. The current loop and realistic switching stage remained active.

| Input | 20 mA crossover / phase margin | 500 mA crossover / phase margin |
| ---: | ---: | ---: |
| 10.8 V | 2.96 kHz / 63.7° | 9.11 kHz / 52.4° |
| 12.0 V | 3.05 kHz / 65.9° | 9.15 kHz / 53.0° |
| 13.2 V | 3.15 kHz / 67.7° | 9.18 kHz / 53.4° |

All six estimates clear the existing ≥45° phase-margin and <12.5 kHz crossover criteria. The lowest full-load margin increased from 47.5° in the baseline to 52.4° in this model. At nominal line, halving the tone amplitude shifted light-load crossover from 3.05 to 2.86 kHz and margin from 65.9° to 68.5°. That sensitivity limits the precision of the light-load estimate. The load steps demonstrate bounded recovery through large excursions. These tests establish local behavior at the tested loads and room temperature. Gain margin, tolerance corners and hot-loop response remain unmeasured. [Loop plot](evidence/loop-response.png) · [Tone measurements](evidence/loop-tones.csv) · [Crossover brackets and repeat windows](evidence/loop-margins.csv)

## The three failed checks

**96 of the 99 unchanged closed-loop checks passed.** The three failures are the 20 mA conduction-mode checks at 10.8, 12 and 13.2 V. The original detector requires |IL| ≤1 µA for at least 30 ns in every cycle to call DCM. In the realistic model the diode stops forward conduction, then the inductor exchanges energy with the switch-node capacitances. The resulting negative current valleys are −4.09, −4.01 and −3.94 mA, respectively. The inherited classifier reports “boundary.” Its verdict is retained in the results. [Original check verdicts](evidence/checks.csv)

A separate waveform diagnostic identifies samples with the PMOS off and the diode reverse-biased. It requires source-minus-gate voltage below 0.65 V and switch-node voltage above +50 mV after turn-off blanking. At 20 mA these intervals occupy **28.2%, 32.0% and 34.5%** of each clock period. At full load they occupy 0%, with positive inductor valleys above 450 mA. At nominal light load the 10 ns timestep repeat gives the same 32.0% interval and a −4.01 mA valley. This supports discontinuous diode conduction with resonant winding current. The 45 mA cases sit close enough to the transition that the classification is criterion-dependent. [Diagnostic table](evidence/diode-mode.csv) · [Switch node, gate and currents at nominal light load](evidence/switching-12-light.csv)

![Switch-node voltage and inductor current after diode turn-off at 12 V](evidence/switching.png)

## Electrical and thermal stress

Peak values use the native 0–16 ms waveform for every case, including startup, load steps and tone injection. RMS and mean values use the final 100 cycles. Thermal estimates use steady-state component power.

| Quantity | Highest modeled value | Comparison |
| --- | ---: | --- |
| PMOS absolute drain-source / gate-source voltage | 13.592 / 13.200 V | 30 V / ±20 V absolute ratings |
| PMOS absolute drain current / gate current | 0.958 / 0.896 A | Drain pulse includes capacitive current. Gate pulse is below the driver's 1.5 A headline drive capability. |
| Diode reverse voltage / peak forward terminal current | 13.364 V / 0.711 A | 40 V reverse rating. Highest measured mean terminal current was 0.290 A against a 1 A average rating under specified mounting conditions. |
| Inductor peak / RMS current | 0.672 / 0.501 A | Typical 1.7 A for a 10% inductance drop. The 20 °C-rise RMS rating is 0.80 A. |
| Output capacitor RMS ripple current | 33.0 mA | 3.2 A rated ripple. Simulated output voltages are well below its 16 V rating. |

At 25 °C ambient the highest steady-case temperature estimates were **26.2 °C for the PMOS, 35.8 °C for the diode and 29.3 °C for the driver**. The largest estimated winding rise was 8.7 °C. The calculation uses 50 °C/W for the PMOS on the datasheet copper fixture, 100 °C/W for the diode on the higher-resistance example mounting, and 149.5 °C/W for the SOIC driver. The winding estimate scales its rated 20 °C rise by modeled copper-plus-core power relative to 0.80² × 0.487 W. At nominal full load, capacitor ESR heating was only 18 µW. PCB copper, airflow, nearby heat sources and wiring inductance are unspecified. Actual junction temperatures and board-level peak voltages require physical evidence. [All-case stresses](evidence/stress.csv) · [Thermal estimates](evidence/thermal.csv) · [Manufacturer sources and model limitations](../../04_simulation/realistic/MODELS.md)

## Sensitivity and numerical checks

- **Hot high-line sensitivity.** At 13.2 V the semiconductor models ran at a fixed 85 °C, maximum room-temperature winding DCR was scaled to 0.670 Ω using a 0.393%/°C copper coefficient, core-loss conductance doubled, and the controller budget increased to 2 mA. Full-load efficiency fell from 88.20% to **86.55%**. Light-load efficiency fell from 57.45% to **50.11%**. Post-processed at 85 °C ambient, the full-load estimates are 86.2 °C PMOS, 93.9 °C diode, 89.3 °C driver and about 97.5 °C winding. Temperatures were not fed back iteratively. This is one combined sensitivity, not a guaranteed worst case.
- **Magnetic loss sensitivity.** Opening the assumed parallel core-loss branch at 12 V full load increased efficiency from 88.82% to **89.17%**. The nominal branch dissipated 11.48 mW. A part-specific AC-loss characterization would reduce this uncertainty.
- **Integration and timestep.** All **50 loss checks passed**. Halving the 100-cycle measurement window into two 50-cycle windows changed efficiency by at most 0.00050 percentage point. Reducing the maximum step from 50 to 10 ns changed nominal full-load efficiency by less than 0.00001 point and light-load efficiency by 0.0034 point. The largest difference between input-minus-output power and the sum of modeled losses was **3.73 µW** across all 14 unperturbed DC and sensitivity records. [Loss check verdicts](evidence/loss-checks.csv) · [Power ledger](evidence/efficiency.csv)

A separate LTspice run in `build/realistic/20261130T034333Z-mjlevdht` repeated the 20 mA and 500 mA cases at all three input voltages with the archived circuit and device models. The `raw_*` columns in the repeat CSV come from integrating that run's waveforms over 15–16 ms, the `log_*` columns agree with its simulator logs, and `archived_eff_pct` is the comparator from the original matrix. At 13.2 V / 20 mA, the repeat RAW has 596,897 samples versus 596,904 in the original. Its unrounded input power matches the repeat CSV. All six efficiencies agree to the reported 0.01 percentage point. [Six-case repeat measurements](evidence/efficiency-repeat.csv) · [Per-case native file comparison](evidence/efficiency-repeat-provenance.csv) · [Final review](../../FINAL_DESIGN_REVIEW.md)

## Reproduce the evidence

Use Windows with LTspice 24 and its installed `standard.mos` and `standard.dio` libraries. The run manifest fingerprints the FDS4435A and 1N5819 model cards. The archived evidence came from LTspice 24.1.9, Python 3.11, NumPy 2.4.6 and Matplotlib 3.10.8. From the project root, use the existing local virtual environment or prepare it with the closed-loop requirements. Each complete run needs about 4.1 GB for the native waveform files.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r scripts\closed_loop_requirements.txt
.\.venv\Scripts\python.exe scripts\run_realistic.py --jobs 3
.\.venv\Scripts\python.exe scripts\analyze_realistic.py 'build\realistic\<printed-run-directory>'
~~~

The runner checks schematic equivalence and executes the original 23-case matrix plus five sensitivities. The analyzer writes its evidence before returning status 1 when checks fail. For this snapshot, status 1 records the three named light-load discrepancies. The original simulator files are in `build/realistic/20261128T050748Z-n0_hykdq`. Portable evidence includes all 28 logs, model hashes, exported netlist, powers, device stresses, loop tones, selected waveform CSVs and plots. [Case and source manifest](evidence/manifest.json) · [LTspice logs](evidence/logs) · [Native schematic export transcript](evidence/schematic-export.txt) · [Run script](../../scripts/run_realistic.py) · [Analysis script](../../scripts/analyze_realistic.py)
