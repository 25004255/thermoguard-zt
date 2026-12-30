# System architecture

```mermaid
flowchart LR
  D[Demand + seed] --> P[Two-node plant]
  P --> S[Lagged sensor]
  S --> H[Authenticated telemetry]
  H --> M[Independent estimates]
  M --> C[Policy controller]
  C -->|next current| P
  C --> E[SQLite transitions]
  P -. evaluation only .-> V[Charts and metrics]
  C --> V
  V --> U[Community and Engineering views]
```

One Uvicorn process owns four Sessions, each with three independent plants. The UI polls for frames after its last tick and requests the full history when run IDs change. Browser language and followed bay stay in local storage. A reset replaces the shared in-memory session. Audit records persist separately. An offline vectorized runner evaluates the three policies plus a passive reference. Replay recomputes a selected schedule with the live Session and checks provenance and outcome.

See [contracts](../backend/models.py), [clock](../backend/main.py), [browser tests](../tests/ui/smoke.py).
