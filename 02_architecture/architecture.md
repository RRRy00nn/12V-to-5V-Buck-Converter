# Open-loop power stage

The 12 V source feeds a voltage-controlled high-side switch. Its output, `sw`, drives the 330 µH inductor. The 47 µF capacitor and 10 Ω load connect from `out` to ground. A freewheel diode connects its anode to ground and cathode to `sw`.

During the on interval the source supplies the load and raises the inductor current. During the off interval positive inductor current forward-biases the diode, pulling `sw` slightly below ground. The inductor continues supplying the load as its current falls. The capacitor carries the AC difference between the inductor and load currents.

| Element | Initial model | Design decision |
| --- | --- | --- |
| Vin and Vgate | Constant 12 V rail and independent 0–1 V pulse | Fixed command duty. The drive is an abstract control signal. |
| S1 | 10 mΩ on, 1 GΩ off, 0.5 V control threshold | Two-state idealized switch. Gate charge and switching losses await a device model. |
| D1 | Piecewise linear, 0.30 V threshold, 20 mΩ forward slope, 100 MΩ reverse slope | Captures the freewheel voltage drop. Charge storage and junction capacitance await a device model. |
| L1 and C1 | 330 µH, 47 µF, zero series resistance | A 1 TΩ inductor shunt makes parallel damping negligible and explicit. The initial ripple estimate uses ideal energy storage. |
| Rload | 10 Ω | Draws 0.5 A at 5 V. |

The schematic uses the installed LTspice primitive symbols. Positive `I(L1)` flows from `sw` to `out`. Both voltage waveforms use ground as their reference.
