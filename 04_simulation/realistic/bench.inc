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
.save V(sw) V(mg) V(drv) V(cs) I(Vin) Id(M1) Ig(M1) I(D1) I(C1) I(Rcore) I(Rcleak) I(Rsh) I(Rgate) I(Sup) I(Sdn) I(Bdriver) I(Icontrol) I(Rload) I(Bload)
.meas TRAN pin AVG -V(in)*I(Vin) FROM 15m TO 16m
.meas TRAN pout AVG V(out)*(I(Rload)+I(Bload)) FROM 15m TO 16m
.meas TRAN pmos AVG V(sw,in)*Id(M1)+V(mg,in)*Ig(M1) FROM 15m TO 16m
.meas TRAN pmos_on AVG if(V(in,mg)>0.9*V(in),V(sw,in)*Id(M1),0) FROM 15m TO 16m
.meas TRAN pgint AVG 3*Ig(M1)*Ig(M1) FROM 15m TO 16m
.meas TRAN pdio AVG -V(sw)*I(D1) FROM 15m TO 16m
.meas TRAN pcu AVG {rcu}*I(L1)*I(L1) FROM 15m TO 16m
.meas TRAN pcore AVG V(sw,cs)*I(Rcore) FROM 15m TO 16m
.meas TRAN pesr AVG {resr}*I(C1)*I(C1) FROM 15m TO 16m
.meas TRAN pleak AVG V(out)*I(Rcleak) FROM 15m TO 16m
.meas TRAN pshunt AVG V(cs,out)*I(Rsh) FROM 15m TO 16m
.meas TRAN parms AVG abs(V(in,drv)*I(Sup))+abs(V(drv)*I(Sdn)) FROM 15m TO 16m
.meas TRAN pgext AVG V(drv,mg)*I(Rgate) FROM 15m TO 16m
.meas TRAN pdrv_bias AVG V(in)*I(Bdriver) FROM 15m TO 16m
.meas TRAN pctrl AVG V(in)*I(Icontrol) FROM 15m TO 16m
.meas TRAN idiode_avg AVG I(D1) FROM 15m TO 16m
.meas TRAN qgate_iavg AVG abs(Ig(M1))/2 FROM 15m TO 16m
.meas TRAN ilrms RMS I(L1) FROM 15m TO 16m
.meas TRAN icrms RMS I(C1) FROM 15m TO 16m
.meas TRAN vds_pk MAX abs(V(sw,in)) FROM 0 TO 16m
.meas TRAN vgs_pk MAX abs(V(mg,in)) FROM 0 TO 16m
.meas TRAN vr_pk MAX V(sw) FROM 0 TO 16m
.meas TRAN id_pk MAX abs(Id(M1)) FROM 0 TO 16m
.meas TRAN if_pk MAX I(D1) FROM 0 TO 16m
.meas TRAN ig_pk MAX abs(Ig(M1)) FROM 0 TO 16m
.meas TRAN il_pk MAX abs(I(L1)) FROM 0 TO 16m
