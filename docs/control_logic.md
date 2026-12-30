# Operator states

NORMAL can move to WARNING during incomplete evidence. A direct high measurement, timeout or qualifying persistent mismatch leads to ISOLATED. Intervention affects the next step. Five new, valid, cool in-band samples at zero current allow RECOVERY. The current remains off until an explicit maintenance confirmation. A failed cool check blocks confirmation. A permanent loss of readings keeps recovery locked. Confirmation removes the simulated fault for the selected branch only. See backend/monitor.py and tests/test_engine_monitor.py.
