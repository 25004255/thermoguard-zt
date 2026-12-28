"""Immutable SI-unit contracts. Ground truth never enters a detector message."""

from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

Policy = Literal["A", "B", "C"]
State = Literal["NORMAL", "WARNING", "ISOLATED", "RECOVERY"]
Reason = Literal[
    "WITHIN_BAND",
    "LOW_PENDING",
    "HIGH_PENDING",
    "SENSOR_SUSPECT",
    "UNEXPECTED_HEATING",
    "OVERHEAT",
    "MISSING_SENSOR",
    "INVALID_DATA",
    "TIMEOUT",
    "MANUAL_VERIFIED",
    "RESYNC",
]
Scenario = Literal[
    "normal",
    "load_change",
    "ventilation_change",
    "overheating",
    "sensor_stuck",
    "hidden_overheating",
    "missing_sensor",
    "blind_spot",
]
Positive = Annotated[float, Field(gt=0)]
NonNegative = Annotated[float, Field(ge=0)]
Identifier = Annotated[
    str, Field(min_length=1, max_length=100, pattern=r"^[a-zA-Z0-9_-]+$")
]


class Contract(BaseModel):
    model_config = ConfigDict(
        strict=True, extra="forbid", allow_inf_nan=False, frozen=True
    )


class Stream(Contract):
    run_id: Identifier
    policy: Policy
    charger_id: Identifier
    tick: int = Field(ge=1)


class Telemetry(Stream):
    time_s: Positive
    current_a: float = Field(ge=0, le=100)
    ambient_c: float = Field(ge=-60, le=90)
    sensor_c: float | None = Field(ge=-100, le=2000)


class AuthenticatedEnvelope(Contract):
    payload: bytes = Field(max_length=4096)
    mac: bytes = Field(min_length=32, max_length=32)


class Assessment(Stream):
    auth_ok: bool
    predicted_c: float
    lower_bound_c: float
    upper_bound_c: float
    residual_c: float | None
    thermal_alert: bool
    status: Reason
    reason: Reason
    streak: int = Field(ge=0)


class Snapshot(Assessment):
    current_a: NonNegative | None
    ambient_c: float | None
    sensor_c: float | None
    time_s: Positive


class ControlEvent(Stream):
    event_time_s: Positive
    previous_state: State
    state: State
    reason: Reason
    sensor_latched: bool
    decision_snapshot: Snapshot
    cut_effective_tick: int | None = Field(default=None, ge=1)


class Thresholds(Contract):
    hot_c: Positive = 57.0
    epsilon_c: Positive = 6.0
    persistence: int = Field(default=5, ge=1)
    timeout: int = Field(default=8, ge=1)
    cool_c: Positive = 40.0
    cool_samples: int = Field(default=5, ge=1)
    allowance_c: NonNegative = 2.0

    @model_validator(mode="after")
    def ordered(self):
        if self.cool_c >= self.hot_c:
            raise ValueError("Cooling limit must be below trip threshold")
        return self


class Model(Contract):
    resistance_ohm: Positive = 0.10
    capacity_j_k: Positive = 48.0
    conductance_w_k: Positive = 0.40


class RunConfig(Contract):
    run_id: Identifier
    seed: int = Field(ge=0)
    scenario: Scenario
    integration_step: Positive = 1.0
    simulation_duration: int = Field(default=900, ge=1, le=86400)
    thresholds: Thresholds = Thresholds()
    model: Model = Model()
    evaluation_id: Identifier = "core"


class RunMetrics(Contract):
    run_id: Identifier
    seed: int = Field(ge=0)
    scenario: Scenario
    policy: Policy
    detected: bool | None
    latency_s: NonNegative | None
    time_above_s: NonNegative
    false_isolation: bool | None
    downtime_pct: float | None = Field(ge=0, le=100)
    intervention_time_s: NonNegative | None


class DemoTruth(Stream):
    ground_truth_c: float
