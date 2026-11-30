# Engineering design review — realistic-model milestone

**Decision for review.** The simulation supports the rated-load efficiency claim for the 12 V to 5 V asynchronous buck. At 12 V and 0.5 A it delivers 2.500 W from 2.815 W for **88.82% efficiency**. The lowest full-load result over the specified input range at room temperature is **88.20%**. A combined 85 °C high-line sensitivity gives **86.55%**. These are circuit-model results with a modeled controller budget, magnetic-loss allowance and specified measurement boundary. [Verification report](../05_verification/realistic/README.md)

| Review item | Disposition | Engineering basis |
| --- | --- | --- |
| 5 V ±5%, 100 kHz, ≤50 mV p-p | Pass at all nine room-temperature DC points | Maximum ripple 3.258 mV p-p. Each steady-state window contained 100 switching pulses in 1 ms. |
| 0.5 A nominal load, 2.5 W output, ≥80% efficiency | Pass in the tested model | Full-load efficiency at 10.8 / 12 / 13.2 V was 89.47 / 88.82 / 88.20%. Power entered through one source including driver and control consumption. |
| Light-load efficiency | Below 80% at both lighter loads | At 12 V and 20 mA the load consumes 100 mW, and gate drive plus control consumes about 52 mW. A light-load efficiency requirement would materially change the design objective. |
| Startup and load steps | Pass against the closed-loop milestone limits | Worst startup 5.0234 V and 0.5954 A. Worst load-step extrema 4.7668 and 5.2067 V. Low-line load application leaves 16.8 mV of voltage margin. |
| Closed-loop stability | Pass at six measured room-temperature operating points | Lowest estimated phase margin 52.4° at 10.8 V/full load. The estimate is local and interpolated. Nonlinear load transitions also settled. |
| Three inherited light-load checks | Open and documented | After diode turn-off the selected device capacitances support resonant inductor current. All three ideal zero-dwell checks fail. A separate terminal-voltage diagnostic identifies both devices blocking for 28.2–34.5% of the cycle. The baseline criteria and verdicts are preserved. |
| Electrical and thermal stress | Preliminary model screen | Peak drain-source voltage magnitude is 13.592 V, inductor peak 0.672 A. Estimated diode junction temperature at the combined hot full-load point is 93.9 °C. Physical mounting and commutation parasitics are unspecified. |

At nominal full load the largest contributors are 122.1 mW winding copper loss and 100.4 mW freewheel-diode loss. The nominal full-load input-power headroom to exactly 80% efficiency is about **310 mW** at fixed 2.5 W output. At 13.2 V it is about **291 mW**. These figures quantify model headroom. Part spread, thermal feedback and measured losses determine how much is realized. [Detailed power ledger](../05_verification/realistic/evidence/efficiency.csv)

## Limits on the decision

The modeled power device and diode use standard LTspice component cards. The driver and controller use a behavioral implementation. Actual driver supply current, winding AC loss, component tolerances, effective capacitance and board parasitics remain important uncertainties. The hot case changes several parameters together. Temperature-dependent loop gain, tolerance corners, PCB-dependent thermal resistance, switching-node overshoot and EMI have no hardware validation. The 16.8 mV load-step margin is the first regulation margin to revisit if the component or layout assumptions change.

The open-loop and closed-loop milestones remain reproducible from their original files. The realistic circuit, scripts and evidence form a separate review snapshot. Hardware readiness and final project sign-off remain open. [Model assumptions](../04_simulation/realistic/MODELS.md) · [Closed-loop baseline](../05_verification/closed_loop/README.md) · [Open-loop baseline](../05_verification/verification_results.md)
