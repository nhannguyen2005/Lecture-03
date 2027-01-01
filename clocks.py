"""Lamport & Vector Clock mechanics plus causal / concurrency (||) operators."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class EventRecord:
    event_id: str
    pid: int
    kind: str  # LOCAL | SEND | RECV
    detail: str
    lamport: int
    vector: tuple[int, ...]


class LamportClock:
    def __init__(self) -> None:
        self.time = 0

    def tick_local(self) -> int:
        self.time += 1
        return self.time

    def tick_send(self) -> int:
        self.time += 1
        return self.time

    def tick_receive(self, incoming_time: int) -> int:
        self.time = max(self.time, incoming_time) + 1
        return self.time


class VectorClock:
    def __init__(self, pid: int, num_processes: int = 3) -> None:
        if not (0 <= pid < num_processes):
            raise ValueError("Invalid pid")
        self.pid = pid
        self.v = [0] * num_processes

    def tick_local(self) -> tuple[int, ...]:
        self.v[self.pid] += 1
        return tuple(self.v)

    def tick_send(self) -> tuple[int, ...]:
        self.v[self.pid] += 1
        return tuple(self.v)

    def tick_receive(self, incoming: tuple[int, ...] | list[int]) -> tuple[int, ...]:
        if len(incoming) != len(self.v):
            raise ValueError("Vector length mismatch")
        for i in range(len(self.v)):
            self.v[i] = max(self.v[i], incoming[i])
        self.v[self.pid] += 1
        return tuple(self.v)


def happens_before(va: tuple[int, ...], vb: tuple[int, ...]) -> bool:
    """True iff Va < Vb (every component <= and at least one strictly <)."""
    return all(a <= b for a, b in zip(va, vb)) and any(a < b for a, b in zip(va, vb))


def is_concurrent(va: tuple[int, ...], vb: tuple[int, ...]) -> bool:
    """Vector concurrency operator (||): neither Va <= Vb nor Vb <= Va."""
    if va == vb:
        return False
    return not happens_before(va, vb) and not happens_before(vb, va)


def compare_vectors(va: tuple[int, ...], vb: tuple[int, ...]) -> str:
    if va == vb:
        return "="
    if happens_before(va, vb):
        return "->"
    if happens_before(vb, va):
        return "<-"
    return "||"

