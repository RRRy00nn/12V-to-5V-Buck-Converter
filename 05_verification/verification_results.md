# First verified open-loop transient

**The nominal steady-state case passed the output-voltage and ripple requirements.** At 12 V input, the converter delivered 2.49984 W to the 10 Ω load. Startup reached 8.256 V before the output settled. The result supports the selected LC filter at this operating point. Input-range regulation and realistic efficiency remain unverified.

## Calculated and measured values

LTspice 24.1.9 ran the reference deck on November 27, 2026, at 19:36 Toronto time. The command duty was 43.1532%, with L = 330 µH and C = 47 µF. The simulator used the normal solver, trapezoidal integration and a 20 ns maximum step over 0–14 ms. All steady-state measurements below use the final 20 cycles, from 13.8 to 14.0 ms. The switching period and on-time use individual 6 V switch-node crossings inside that window. [LTspice log](evidence/ltspice-log.txt)

| Quantity | Analytical prediction | LTspice result | Interpretation |
| --- | ---: | ---: | --- |
| Mean output | 5 V | 4.999841 V | Within 4.75–5.25 V |
| Output range | Centered on 5 V | 4.998567–5.001002 V | Entire final window within the voltage band |
| Output ripple | 2.433 mV p-p | 2.43485 mV p-p | 4.87% of the 50 mV limit |
| Load current / power | 0.500 A / 2.500 W | 0.499984 A / 2.499841 W | Average current and average instantaneous load power |
| Switch node low / high | −0.310 / 11.995 V | −0.310914 / 11.995457 V | Forward diode clamp and high-side conduction levels |
| Mean inductor current | 0.500 A | 0.499984 A | Agrees with the load current |
| Inductor valley / peak | 0.45426 / 0.54574 A | 0.454252 / 0.545707 A | Positive throughout the final window |
| Inductor ripple | 91.47 mA p-p | 91.455 mA p-p | Triangular current in continuous conduction |
| Period / frequency | 10 µs / 100 kHz | 10.00114 µs / 99.9886 kHz | Single-period extraction within 0.1% |
| Effective duty | 43.1532% | 43.1587% | Measured on-time 4.31636 µs |

The inductor current rises while the switch node is near the input rail and falls while the diode conducts. The output reaches its ripple extrema when inductor current crosses the load current. The two adjacent ten-cycle output averages differ by 0.0607 µV. Independent subtraction of the RAW voltage extrema reproduces the log ripple to within 1 µV. [Automated checks](evidence/checks.md) · [Final-window samples in SI units](evidence/final-window.csv)

## Startup observation

Starting from the DC operating point and immediately applying the fixed duty excited the LC filter. The saved transient reached **8.25579 V at 0.38884 ms**, about 65.1% above the 5 V target. The highest inductor current was **2.04119 A at 0.21432 ms**. These are full-record sample peaks extracted by Python. The nominal steady-state pass applies only to the final measurement window.

![Full startup voltage and steady-state switching waveforms](evidence/waveforms.png)

## Evidence and diagnostics

- LTspice exported the schematic before simulation. The comparison matched primitive instances, ordered terminals, component values, model parameters, source pulses and analysis directives. It normalizes case, spaces, and the micro prefix, and omits title, comments and the schematic back-annotation marker. [Native export transcript](evidence/schematic-export.txt) · [Source and export checksums](evidence/equivalence.txt)
- Initial batch setup encountered LTspice first-run dialogs. The working runner uses a per-run settings file and explicit batch/run flags. An earlier transient saved only the final 0.4 ms. LTspice rebased the RAW time coordinates, and its absolute-time measurements failed. Saving from zero restored the intended time axis. The circuit and acceptance limits stayed the same.
- The accepted log contains all 16 measurements. Direct Newton iteration succeeded at the operating point, and the log contains no convergence or measurement warnings. Original simulator files remain locally in `build/runs/20261128T003612Z-yscwb_c1`. The portable transcripts omit the machine-specific directory prefix. [Solver and measurement log](evidence/ltspice-log.txt)

The 10.8–13.2 V input range, load changes, compensated control response, component losses and the ≥80% efficiency target await later milestones.
