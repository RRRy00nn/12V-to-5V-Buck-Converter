* Unity voltage feedback, Type II outer loop, ramp-compensated peak-current PWM
.subckt peak_pwm fb sense inj gate
Vstart ss 0 PWL(0 0 5m 5)
Berror err 0 V=V(ss)+V(inj)-V(fb)
Bpre pre 0 V=3*V(err)+V(state)
Bint 0 state I=1u*(14000*V(err)+30000*(limit(V(pre),0,0.80)-V(pre)))
Cint state 0 1u
Rleak state 0 100Meg
Rroll pre filt 1k
Croll filt 0 4.9736n
Bcommand cmd 0 V=limit(V(filt),0,0.80)
Vramp ramp 0 PULSE(0 0.25 0 9.99u 5n 5n 10u)
Vclock clock 0 PULSE(0 1 5n 2n 2n 12n 10u)
Breset reset 0 V=if(V(cmd)<1m,1,if(V(ramp)>0.225,1,limit(0.5+2000*(V(sense)+V(ramp)-V(cmd)),0,1)))
Bset set 0 V=if(V(reset)<0.5,V(clock),0)
Alatch set reset 0 0 0 0 gate 0 SRFLOP Td=2n Trise=2n Tfall=2n
.ends peak_pwm
