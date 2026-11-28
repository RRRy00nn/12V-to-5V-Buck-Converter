# Converter requirements and acceptance

Scope is a simulation-only asynchronous DC–DC buck converter. The nominal open-loop milestone evaluates one operating point. Regulation and efficiency require later models and operating cases.

| ID | Requirement | Verification |
| --- | --- | --- |
| R1 | 12 V nominal input, operating range 10.8–13.2 V DC | Use 12 V for the first run. Evaluate the endpoints and nominal voltage with feedback in a later milestone. |
| R2 | 5 V output, ±5% | Accept 4.75–5.25 V DC in steady state. For the nominal run also report minimum and maximum voltage. |
| R3 | Maximum rated output 0.5 A, 2.5 W | Use a 10 Ω resistive load at the nominal design point. Record average load current and average instantaneous load power. The ratings describe the design load, rather than an overcurrent trip point. |
| R4 | 100 kHz switching | Set a 10 µs command period. Measure the period between two consecutive rising switch-node crossings at 6 V. |
| R5 | Output ripple ≤50 mV peak-to-peak | Subtract minimum output voltage from maximum across the final 20 complete switching periods. |
| R6 | Efficiency ≥80% with realistic models | At rated nominal load, use average load power divided by average input power, including modeled drive and control losses. Record the evaluation conditions. Pending the realistic-model milestone. |
| R7 | Asynchronous topology | Verify a high-side switch, diode from ground to the switch node, and series L / shunt C output filter in both circuit representations. |

The following nominal-model diagnostics are engineering choices. They support interpretation of this run.

- Average output over each of the last two 100 µs windows must agree within 1 mV to accept the reported steady state.
- Allow 0.1% for numeric extraction of switching frequency. Use ±0.1 V around each predicted switching level and ±5% around predicted inductor ripple to check waveform behavior. Confirm the inductor valley remains positive at the nominal load.
- Startup, load-step recovery, control stability, and realistic losses remain future review items. The brief gives no transient excursion or settling-time limits.
