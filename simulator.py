"""3-thread concurrent Logical Clock Simulator (P0, P1, P2) over thread-safe Queues."""

from __future__ import annotations

import queue
import threading
from dataclasses import dataclass
from typing import Any

from clocks import EventRecord, LamportClock, VectorClock, is_concurrent


@dataclass(frozen=True)
class Message:
    sender: int
    receiver: int
    payload: str
    lamport: int
    vector: tuple[int, ...]


class ProcessNode(threading.Thread):
    def __init__(
        self,
        pid: int,
        queues: list[queue.Queue[Message]],
        script: list[tuple[str, Any]],
        log_lock: threading.Lock,
        event_log: list[EventRecord],
        barrier: threading.Barrier,
    ) -> None:
        super().__init__(name=f"P{pid}", daemon=True)
        self.pid = pid
        self.queues = queues
        self.script = script
        self.log_lock = log_lock
        self.event_log = event_log
        self.barrier = barrier
        self.lamport = LamportClock()
        self.vector = VectorClock(pid, num_processes=len(queues))
        self._local_seq = 0

    def _record(self, kind: str, detail: str, l_ts: int, v_ts: tuple[int, ...]) -> None:
        self._local_seq += 1
        rec = EventRecord(
            event_id=f"P{self.pid}.e{self._local_seq}",
            pid=self.pid,
            kind=kind,
            detail=detail,
            lamport=l_ts,
            vector=v_ts,
        )
        with self.log_lock:
            self.event_log.append(rec)

    def run(self) -> None:
        # Synchronize thread launch so all 3 processes execute concurrently
        self.barrier.wait()
        for op, arg in self.script:
            if op == "LOCAL":
                l_ts = self.lamport.tick_local()
                v_ts = self.vector.tick_local()
                self._record("LOCAL", str(arg), l_ts, v_ts)
            elif op == "SEND":
                dest, payload = arg
                l_ts = self.lamport.tick_send()
                v_ts = self.vector.tick_send()
                self._record("SEND", f"to P{dest}: {payload}", l_ts, v_ts)
                self.queues[dest].put(Message(self.pid, dest, payload, l_ts, v_ts))
            elif op == "RECV":
                msg = self.queues[self.pid].get(timeout=5.0)
                l_ts = self.lamport.tick_receive(msg.lamport)
                v_ts = self.vector.tick_receive(msg.vector)
                self._record(
                    "RECV",
                    f"from P{msg.sender}: {msg.payload} (msg L={msg.lamport}, V={list(msg.vector)})",
                    l_ts,
                    v_ts,
                )
            elif op == "BARRIER":
                self.barrier.wait()


def run_simulation() -> tuple[list[EventRecord], list[tuple[EventRecord, EventRecord]]]:
    queues: list[queue.Queue[Message]] = [queue.Queue() for _ in range(3)]
    log_lock = threading.Lock()
    event_log: list[EventRecord] = []
    barrier = threading.Barrier(3)

    # Deliberately mixes causal chains (P0 -> P1 -> P2) and concurrent updates (P0 || P2, P1 || P2)
    scripts: list[list[tuple[str, Any]]] = [
        [
            ("LOCAL", "write(x=10)"),
            ("SEND", (1, "sync(x=10)")),
            ("BARRIER", None),
            ("RECV", None),
            ("LOCAL", "commit(x)"),
        ],
        [
            ("RECV", None),
            ("LOCAL", "update(x=20)"),
            ("SEND", (2, "sync(x=20)")),
            ("BARRIER", None),
            ("SEND", (0, "ack(x=20)")),
        ],
        [
            ("LOCAL", "write(x=99) [independent]"),
            ("BARRIER", None),
            ("RECV", None),
            ("LOCAL", "merge_conflict(x)"),
        ],
    ]

    threads = [
        ProcessNode(pid, queues, scripts[pid], log_lock, event_log, barrier)
        for pid in range(3)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=10.0)
        if t.is_alive():
            raise RuntimeError(f"Thread {t.name} timed out")

    conflicts: list[tuple[EventRecord, EventRecord]] = []
    for i in range(len(event_log)):
        for j in range(i + 1, len(event_log)):
            ea, eb = event_log[i], event_log[j]
            if ea.pid != eb.pid and is_concurrent(ea.vector, eb.vector):
                conflicts.append((ea, eb))

    return event_log, conflicts

