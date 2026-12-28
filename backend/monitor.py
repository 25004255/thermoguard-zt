"""Defensive processing of simulated telemetry. No physical I/O."""

from dataclasses import dataclass
import hmac
import secrets
from pydantic import ValidationError
from .models import (
    AuthenticatedEnvelope,
    ControlEvent,
    Model,
    Policy,
    Snapshot,
    Telemetry,
    Thresholds,
)
from .physics import ThermalEnvelope, euler


class Authenticator:
    """Per-run, per-charger ephemeral keys. Authenticate bytes before JSON parsing."""

    def __init__(self, run_id: str, chargers: list[str]):
        self.run_id = run_id
        self._keys = {name: secrets.token_bytes(32) for name in chargers}
        self.last_tick: dict[tuple[str, str, str], int] = {}

    def sign(self, sample: Telemetry) -> AuthenticatedEnvelope:
        payload = sample.model_dump_json().encode()
        return AuthenticatedEnvelope(
            payload=payload,
            mac=hmac.digest(self._keys[sample.charger_id], payload, "sha256"),
        )

    def accept(
        self, packet: AuthenticatedEnvelope, charger: str, policy: Policy, tick: int
    ) -> Telemetry | None:
        key = self._keys.get(charger)
        if key is None or not hmac.compare_digest(
            packet.mac, hmac.digest(key, packet.payload, "sha256")
        ):
            return None
        try:
            sample = Telemetry.model_validate_json(packet.payload)
        except ValidationError:
            return None
        stream = (self.run_id, policy, charger)
        if (sample.run_id, sample.policy, sample.charger_id) != stream:
            return None
        if (
            sample.tick != tick
            or sample.time_s != tick
            or tick <= self.last_tick.get(stream, 0)
        ):
            return None
        self.last_tick[stream] = tick
        return sample


@dataclass
class Monitor:
    """One one-second watchdog per stream, independent of incoming packet count.

    A full packet gap breaks continuity. Continue integrating available current,
    but withhold residual decisions until the first new complete sample anchors
    the estimator. This resync trusts one measurement and can conceal a bias.
    Never clear a controller latch here.
    """

    run_id: str
    charger_id: str
    policy: Policy
    estimate: float
    limits: Thresholds = Thresholds()
    model: Model = Model()
    signed_streak: int = 0
    last_complete: int = 0
    gap: bool = False

    def __post_init__(self):
        self.band = ThermalEnvelope(self.estimate, self.estimate)

    def observe(
        self, auth: Authenticator, tick: int, packet: AuthenticatedEnvelope | None
    ) -> Snapshot:
        sample = (
            auth.accept(packet, self.charger_id, self.policy, tick) if packet else None
        )
        observed = sample.sensor_c if sample else None
        limits = self.limits
        residual = None
        direction = 0
        if sample is None:
            self.gap = True
            status = "INVALID_DATA"
        else:
            self.estimate = euler(
                self.estimate, sample.current_a, sample.ambient_c, 1.0, self.model
            )
            self.band.advance(sample.current_a, sample.ambient_c, 1.0)
            if observed is None:
                status = "MISSING_SENSOR"
            else:
                self.last_complete = tick
                if self.gap:
                    self.estimate = observed
                    self.band = ThermalEnvelope(observed, observed)
                    self.gap = False
                    status = "RESYNC"
                else:
                    residual = observed - self.estimate
                    status = "WITHIN_BAND"
                if observed >= limits.hot_c:
                    status = "OVERHEAT"
        lo = self.band.low - limits.allowance_c
        hi = self.band.high + limits.allowance_c
        if self.policy == "B":
            lo, hi = self.estimate - limits.epsilon_c, self.estimate + limits.epsilon_c
        if self.policy != "A" and status == "WITHIN_BAND":
            direction = 1 if observed > hi else -1 if observed < lo else 0
        self.signed_streak = direction + (
            self.signed_streak if direction * self.signed_streak > 0 else 0
        )
        persistent = abs(self.signed_streak) >= limits.persistence
        if direction > 0:
            status = "UNEXPECTED_HEATING" if persistent else "HIGH_PENDING"
        elif direction < 0:
            status = "SENSOR_SUSPECT" if persistent else "LOW_PENDING"
        reason = "TIMEOUT" if tick - self.last_complete >= limits.timeout else status
        return Snapshot(
            run_id=self.run_id,
            charger_id=self.charger_id,
            policy=self.policy,
            tick=tick,
            time_s=float(tick),
            auth_ok=sample is not None,
            current_a=sample.current_a if sample else None,
            ambient_c=sample.ambient_c if sample else None,
            sensor_c=observed,
            predicted_c=self.estimate,
            lower_bound_c=lo,
            upper_bound_c=hi,
            residual_c=residual,
            thermal_alert=persistent or status == "OVERHEAT",
            status=status,
            reason=reason,
            streak=abs(self.signed_streak),
        )


@dataclass
class Controller:
    """Isolation decided after interval t, so interval t+1 has zero load."""

    limits: Thresholds = Thresholds()
    state: str = "NORMAL"
    sensor_latched: bool = False
    cool_count: int = 0
    decision: Snapshot | None = None
    latest: Snapshot | None = None

    @property
    def stopped(self) -> bool:
        return self.state in ("ISOLATED", "RECOVERY")

    def _transition(self, new: str, s: Snapshot, reason: str) -> ControlEvent | None:
        if new == self.state:
            return None
        previous = self.state
        self.state = new
        return ControlEvent(
            run_id=s.run_id,
            charger_id=s.charger_id,
            policy=s.policy,
            tick=s.tick,
            event_time_s=s.time_s,
            previous_state=previous,
            state=new,
            reason=reason,
            sensor_latched=self.sensor_latched,
            decision_snapshot=s,
            cut_effective_tick=s.tick + 1
            if new == "ISOLATED" and previous != "RECOVERY"
            else None,
        )

    def update(self, s: Snapshot) -> ControlEvent | None:
        self.latest = s
        if s.reason in ("SENSOR_SUSPECT", "TIMEOUT"):
            self.sensor_latched = True
        if self.stopped:
            cool = (
                s.status == "WITHIN_BAND"
                and s.auth_ok
                and s.current_a == 0
                and s.sensor_c is not None
                and max(s.sensor_c, s.predicted_c) < self.limits.cool_c
            )
            self.cool_count = self.cool_count + 1 if cool else 0
            new = (
                "RECOVERY"
                if self.cool_count >= self.limits.cool_samples
                else "ISOLATED"
            )
        elif s.thermal_alert or s.reason == "TIMEOUT":
            self.decision = s
            new = "ISOLATED"
        else:
            new = "NORMAL" if s.status == "WITHIN_BAND" else "WARNING"
        return self._transition(new, s, s.reason)

    def confirm_maintenance(self) -> ControlEvent | None:
        if self.state != "RECOVERY" or self.latest is None:
            return None
        self.sensor_latched = False
        self.cool_count = 0
        self.decision = None
        return self._transition("NORMAL", self.latest, "MANUAL_VERIFIED")
