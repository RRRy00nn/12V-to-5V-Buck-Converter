# Nominal analytical design

Assume periodic steady state, continuous inductor current and small output ripple. Use the rated current to approximate conduction drops over each switching interval. These are predictions for the 12 V case.

| Quantity | Derivation | Calculated value |
| --- | --- | ---: |
| Load and power | R = V/I, P = VI | 10 Ω, 2.5 W |
| Switching period | T = 1/f | 10 µs |
| Ideal duty | D = 5/12 | 41.667% |
| On-state switch node | Vh = 12 − 0.5 × 0.010 | 11.995 V |
| Freewheel switch node | Vl = −(0.30 + 0.5 × 0.020) | −0.310 V |
| Applied duty | D = (5 − Vl)/(Vh − Vl) | 43.1532% |
| Switch conduction time | D × T | 4.31532 µs |
| Nominal minimum L for 0.10 A ripple | (Vh − 5)DT / 0.10 | 301.86 µH |
| Inductor ripple with 330 µH | ΔI = (Vh − 5)DT / L | 91.47 mA p-p |
| Valley and peak | 0.5 ∓ ΔI/2 | 0.45426 A, 0.54574 A |
| Minimum ideal C for 50 mV ripple | C ≥ ΔI/(8f × 0.050) | 2.29 µF |
| Capacitive ripple with 47 µF | ΔV = ΔI/(8fC) | 2.433 mV p-p |

Zero average inductor voltage requires D(Vh − 5) + (1 − D)(Vl − 5) = 0. Using the lossless duty with this diode would produce approximately 4.82 V at nominal load. The implemented duty is fixed at the calculated nominal value. A 10 ns linear rise and fall with a 50% threshold adds 10 ns to the flat pulse width, so the source specifies a flat width of DT − 10 ns.

The 0.10 A sizing goal is 20% of rated current at nominal input. Selecting 330 µH exceeds the minimum and leaves a positive current valley. The capacitor sees approximately triangular zero-mean current. Its positive charge per period is ΔI × T/8. A 47 µF starting value leaves ripple allowance for capacitor ESR, whose first-order contribution is ESR × ΔI. Effective capacitance, temperature, tolerances, saturation and load-step response still require later evaluation. [Texas Instruments, Basic Calculation of a Buck Converter's Power Stage](https://www.ti.com/lit/an/slva477c/slva477c.pdf)
