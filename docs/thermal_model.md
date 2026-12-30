# Thermal integration

With constant current and room temperature, equilibrium is Ta + I²R/G and the decay time is C/G. The nominal update adds dt × (I²R − G(T − Ta))/C each tick. At 8 A, 30 °C ambient and nominal parameters, equilibrium is 46 °C. Compare this analytic solution with smaller Euler steps in tests/test_engine_physics.py. The plant exchanges Q = 1.2(T1 − T2) W. Node 1 gains I²R − Q and node 2 gains Q − G2a(T2 − Ta). A packet gap invalidates the observational history. Resynchronization from a fresh measurement can import its bias. See [model details](../backend/README.md).
