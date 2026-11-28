# Closed-loop voltage regulator

The controller adjusts the high-side switch duty every 10 µs. It retains the baseline 330 µH inductor, 47 µF capacitor, 10 mΩ switch and piecewise-linear freewheel diode. A 0 V source senses inductor current without adding series resistance. A current-controlled voltage source scales that signal at 1 V/A. The output voltage is sensed directly with unity feedback. [Schematic](../04_simulation/closed_loop/buck_closed_loop.asc) · [Controller subcircuit](../04_simulation/closed_loop/peak_pwm.inc)

## Current-programmed PWM

At the beginning of each clock period, a set/reset latch turns the switch on if the current command permits it. The comparator resets the latch when sensed inductor current plus a rising artificial ramp reaches the command. The latch holds the switch off until the next clock. A separate ramp threshold caps duty at approximately 90%. As the input rises, current increases faster during the on interval and reaches the commanded peak sooner. The voltage loop adjusts that command to deliver the load current.

The 0–0.25 V ramp rises in 9.99 µs and corresponds to 25.0 kA/s at the ideal sensor. For comparison, the inductor down-slope magnitude at 5 V is approximately (5 + 0.31)/330 µH = 16.1 kA/s. Artificial slope compensation damps cycle-to-cycle current perturbations. The command is bounded to 0–0.80 A equivalent. The positive ramp reduces the actual trip current by its instantaneous value. Comparator and latch dynamics, including a 2 ns latch delay, still allow small excursions around a trip threshold.

The inner loop makes the inductor behave approximately as a commanded current source at frequencies well below switching in CCM. This supports a Type II outer compensator. DCM changes the command-to-average-current gain because the diode turns off within a period. The switched-model injection tests therefore cover both light and full load. [Sheehan, Understanding and Applying Current-Mode Control Theory](https://www.ti.com/lit/an/snva555/snva555.pdf)

## Voltage compensation

Let e = soft-start reference + test injection − output voltage. In normal operation the test injection is zero. The controller adds proportional and integral terms, applies a high-frequency pole, then bounds the resulting peak-current command.

| Parameter | Implemented value | Function |
| --- | ---: | --- |
| Proportional gain Kp | 3.0 A/V | Immediate current correction following an output error |
| Integral gain Ki | 14,000 A/(V·s) | Removes steady voltage error |
| PI zero, Ki/(2πKp) | 743 Hz | Restores phase above the integrator region |
| High-frequency pole | 32.0 kHz | 1 kΩ and 4.9736 nF filter the command |
| Anti-windup gain | 30,000/s | Drives the integrator back toward an attainable command |
| Soft-start | 0 to 5 V in 5 ms | Limits charging demand at startup |

In the unsaturated region the compensator is approximately **Gc(s) = (Kp + Ki/s)/(1 + s/ωp)**. A 100 MΩ resistor across the 1 µF integration capacitor defines the DC operating point and puts the integrator leak pole near 0.0016 Hz. Outside the command bounds, the integrator receives a correction proportional to the difference between its bounded and unbounded PI output. The high-frequency filter and saturation remain active in the switching simulations.

For initial sizing, use the full-load approximation Vout/Icommand ≈ R/(1 + sRC). With 10 Ω and 47 µF the load pole is 339 Hz. Well above that pole the capacitive response suggests fc ≈ Kp/(2πC) = 10.2 kHz. This estimate omits current-loop dynamics, PWM sampling and the compensator roll-off. The switching-model measurement supplies the reported crossover and phase margin.

During tuning, an initial Kp of 2.0 A/V, Ki of 8,168 A/(V·s) and 25 kHz pole produced 4.747–5.265 V on the nominal load-step pair. Increasing proportional gain and raising the roll-off pole reduced the excursion. The selected controller trades faster full-load response for less phase margin than at light load. [Measured response and design limits](../05_verification/closed_loop/README.md)

## Startup and scope

The 5 ms ramp requests approximately C × dV/dt = 47 mA to charge the output capacitor, in addition to instantaneous load demand. The current-command bound also limits the drive available during large errors. The asynchronous power stage can source current and freewheel to zero. Following a load release, the remaining load must discharge excess output-capacitor energy, which lengthens recovery.

The controller uses ideal sensors, a behavioral compensator, an ideal reference and a logic gate driver. ADC quantization, real driver supply current, MOSFET switching loss, capacitor ESR, inductor DCR, saturation, tolerances and thermal behavior remain for the realistic-component milestone.
