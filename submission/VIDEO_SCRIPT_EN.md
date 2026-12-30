# ThermoGuard-ZT · 150 s · EN

## 0–15 s

We are competing in the College+ division of Cosmo Hacks. Imagine plugging in your electric scooter at the dorm and walking to class. How would you know if the temperature reading stopped making sense?

## 15–40 s

This is ThermoGuard. Everything here is simulated. Choose your parking spot to see a sensor reading and the time spent charging. I’ll start Guided Demo. The student has just connected at EV-03. The other scooters have separate charging sessions. EV-04 is empty. Watch the blue scooter and the alert above the map.

## 40–65 s

The sensor stays near room temperature. Our simulated monitor noticed a persistent mismatch and paused charging. The student can tell the duty desk exactly which spot needs attention. Even after the connector cools, the simulation waits for a manual check. Let’s look at the evidence. The reading is authenticated, yet a faulty sensor can still sign an inaccurate value.

## 65–90 s

The dotted trace is the simulated connector temperature. The monitor never sees it. A separate model estimates how the current should heat the connector. Policy C allows a range of plausible responses. Five measurements below that range and its extra margin triggered isolation here. The next step has zero current. The decision inspector keeps the original readings available.

## 90–110 s

Compare three policies. A checks the sensor threshold. B adds a fixed tolerance. C uses the estimated range. On 299 healthy stress schedules B interrupted 22 and C interrupted six. But in the overheating group C accumulated 209 hot seconds compared with 103 for B.

## 110–130 s

Python simulates the connector and its housing separately. FastAPI serves the dashboard, SQLite records changes, and JavaScript plots the samples. OpenAI Codex helped design the interface, implement the models, run automated tests and draft documentation. The repository includes the code and the assumptions behind these results.

## 130–150 s

Here is a case all three missed. A plausible reading can hide real heating in the simulation. This prototype cannot certify a charger or prevent a fire. Its value for a campus is a way to practice recognizing uncertain readings, communicating a problem and asking for a human check.
