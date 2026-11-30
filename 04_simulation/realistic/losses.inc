* Actual energy for the gate comes from the same input source as the PMOS.
.include loss_case.inc
Abuf gate 0 0 0 0 0 delayed 0 BUF Td=30n Trise=2n Tfall=2n
Sup in drv 0 delayed DRVUP
Sdn drv 0 delayed 0 DRVDN
.model DRVUP SW(Ron=7 Roff=1G Vt=-0.5 Vh=0)
.model DRVDN SW(Ron=7 Roff=1G Vt=0.5 Vh=0)
Rgate drv mg 4.7
Bdriver in 0 I=100u+900u*V(gate)+200u
Icontrol in 0 {iqctrl}
Rcore sw cs {rcoreval}
Rcleak out 0 106.667k
