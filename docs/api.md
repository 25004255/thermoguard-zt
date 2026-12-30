# Local API

Open /docs for typed request bodies. GET /api/health verifies startup. GET /api/state?since=300 returns later frames or the last frame. Send run_id to detect another tab resetting. GET /api/chargers, /api/settings, /api/scenarios and /api/demo/truth expose current data. GET /api/events accepts run_id, limit (1–200) and offset. GET /api/export.csv and /api/export.json download the current run.

POST /api/guided, /api/demo, /api/pause and /api/resume control the shared session. POST /api/reset accepts {"scenario":"sensor_stuck","seed":42}. POST /api/speed accepts {"speed":10}. POST /api/recover accepts {"charger_id":"EV-03","policy":"C"} after explicit confirmation. Input violations return 422 and locked recovery returns 409.

GET /api/research, /api/research/rows and /api/research/replay?seed=2700 read results. POST /api/benchmark/run launches the runner. Check GET /api/benchmark for completion before reading new outputs.
