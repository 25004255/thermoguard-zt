# ThermoGuard-ZT

## Inspiration
A student leaves an electric motorbike charging while attending class. A dorm attendant sees a reassuring temperature reading. What if the sensor is stuck? This is a campus design hypothesis awaiting interviews.

## What it does
Select a bay, follow a simulated reading and see why charging paused. The alert gives the student a location to report. A supervisor can review the original evidence and confirm a simulated repair. Engineering View separates the reported temperature from hidden simulation truth.

## How we built it
A Python two-node plant generates observations. An independent estimator checks plausible heating. FastAPI serves local JavaScript and Chart.js, and SQLite records state changes. Signed messages, paired schedules and reproducible replay let reviewers test the assumptions.

## Challenges
An authentic message can carry a bad measurement. A wider interval tolerates harmless variation but can delay intervention. Separate plants after each intervention prevent a stopped charger from cooling the other policies' traces.

## Accomplishments
The lab reproduces 880 schedules. In the 299 healthy stress schedules, fixed residual B interrupted 22 and uncertainty-aware C interrupted 6. In the overheating subgroup C accumulated 209 hot seconds versus 103 for B.

## What we learned
All three policies missed every blind-spot schedule. A plausible reading can conceal heating. Results apply only to the simulated conditions.

## Next steps
Test comprehension with volunteers, compare an additional independent measurement and freeze a fresh evaluation before tuning. No physical protection or deployment is claimed.

## AI disclosure
OpenAI Codex assisted with implementation, experiments, user interface, automated testing and writing. Students must review this draft, document their own work and confirm eligibility before submission.
