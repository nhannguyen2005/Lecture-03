"""Lecture 03 — Multi-Threaded Lamport & Vector Clock Simulator."""

from __future__ import annotations

from clocks import compare_vectors
from simulator import run_simulation


def main() -> None:
    print("=" * 84)
    print("INT1405 Lecture 03 — Logical Clock Simulator (3 Threads: P0, P1, P2 + Queues)")
    print("=" * 84)

    events, conflicts = run_simulation()

    print("\n[1] EVENT EXECUTION LOG (Lamport Clock & 3-Process Vector Clock)")
    print(f"{'Event':<8} {'Proc':<5} {'Type':<6} {'L':<4} {'Vector [P0,P1,P2]':<18} Detail")
    print("-" * 84)
    for ev in events:
        print(
            f"{ev.event_id:<8} P{ev.pid:<4} {ev.kind:<6} {ev.lamport:<4} "
            f"{str(list(ev.vector)):<18} {ev.detail}"
        )

    print(f"\n[2] CONCURRENCY CONFLICT DETECTION (Vector Operator ||): {len(conflicts)} pairs found")
    for ea, eb in conflicts:
        lamport_note = (
            f"L({ea.event_id})={ea.lamport} vs L({eb.event_id})={eb.lamport} "
            "(Lamport alone cannot prove concurrency!)"
        )
        print(
            f"  CONFLICT: {ea.event_id} {list(ea.vector)} || {eb.event_id} {list(eb.vector)} "
            f"-> {lamport_note}"
        )

    # Highlight explicit causal vs concurrent check
    by_id = {e.event_id: e for e in events}
    print("\n[3] CAUSALITY SPOT CHECKS")
    pairs = [("P0.e1", "P1.e1"), ("P0.e1", "P2.e1"), ("P1.e3", "P2.e2"), ("P0.e2", "P0.e4")]
    for a_id, b_id in pairs:
        if a_id in by_id and b_id in by_id:
            a, b = by_id[a_id], by_id[b_id]
            rel = compare_vectors(a.vector, b.vector)
            print(f"  {a_id} {list(a.vector)}  {rel}  {b_id} {list(b.vector)}")


if __name__ == "__main__":
    main()

