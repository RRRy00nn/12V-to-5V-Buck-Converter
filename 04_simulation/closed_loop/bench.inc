* Load step from 8 to 11 ms, 5 us edges. gstep=0 disables the added load.
Vstep step 0 PWL(0 0 8m 0 8.005m 1 11m 1 11.005m 0)
Bload out 0 I={gstep}*V(step)*V(out)
* Coherent multisine for loop identification; ainj is the peak per tone in volts.
Binj inj 0 V={ainj}*u(time-7m)*(
+ sin(2*pi*500*time+0.00000000) +
+ sin(2*pi*1000*time+0.00000000) +
+ sin(2*pi*2000*time+0.52359878) +
+ sin(2*pi*3000*time+1.57079633) +
+ sin(2*pi*4000*time+3.14159265) +
+ sin(2*pi*5000*time+5.23598776) +
+ sin(2*pi*6000*time+1.57079633) +
+ sin(2*pi*7500*time+4.71238898) +
+ sin(2*pi*9000*time+2.09439510) +
+ sin(2*pi*12000*time+0.00000000) +
+ sin(2*pi*16000*time+4.71238898) +
+ sin(2*pi*20000*time+3.66519143))
.options plotwinsize=0 numdgt=10
.save V(in) V(out) V(gate) V(inj) I(L1)
.tran 0 16m 0 {tmax}
.meas TRAN vavg AVG V(out) FROM 15m TO 16m
.meas TRAN vmin MIN V(out) FROM 15m TO 16m
.meas TRAN vmax MAX V(out) FROM 15m TO 16m
.meas TRAN vpp PP V(out) FROM 15m TO 16m
.meas TRAN ilmin MIN I(L1) FROM 15m TO 16m
.meas TRAN ilmax MAX I(L1) FROM 15m TO 16m
.meas TRAN ilavg AVG I(L1) FROM 15m TO 16m
.meas TRAN startup_vmax MAX V(out) FROM 0 TO 7.9m
.meas TRAN startup_ipk MAX I(L1) FROM 0 TO 7.9m
