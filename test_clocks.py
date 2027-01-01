"""Automated tests for Lecture 03 — Lamport Clocks, Vector Clocks & Concurrency (||)."""

import unittest

from clocks import LamportClock, VectorClock, compare_vectors, happens_before, is_concurrent
from simulator import run_simulation


class TestLecture03(unittest.TestCase):
    def test_lamport_clock_rules(self) -> None:
        p0 = LamportClock()
        p1 = LamportClock()
        self.assertEqual(p0.tick_local(), 1)
        msg_ts = p0.tick_send()
        self.assertEqual(msg_ts, 2)
        # Receiving timestamp 2 when local is 0 -> max(0, 2) + 1 = 3
        self.assertEqual(p1.tick_receive(msg_ts), 3)
        # Receiving older timestamp 1 when local is 3 -> max(3, 1) + 1 = 4
        self.assertEqual(p1.tick_receive(1), 4)

    def test_vector_clock_componentwise_merge_and_operators(self) -> None:
        v0 = VectorClock(0, 3)
        v1 = VectorClock(1, 3)
        v2 = VectorClock(2, 3)

        t0 = v0.tick_send()      # (1, 0, 0)
        t2 = v2.tick_local()     # (0, 0, 1)
        self.assertTrue(is_concurrent(t0, t2))
        self.assertEqual(compare_vectors(t0, t2), "||")

        t1 = v1.tick_receive(t0)  # (1, 1, 0)
        self.assertTrue(happens_before(t0, t1))
        self.assertEqual(compare_vectors(t0, t1), "->")
        self.assertTrue(is_concurrent(t1, t2))

        t2_after = v2.tick_receive(t1)  # max((0,0,1), (1,1,0)) + e2 = (1, 1, 2)
        self.assertEqual(t2_after, (1, 1, 2))
        self.assertTrue(happens_before(t1, t2_after))
        self.assertTrue(happens_before(t0, t2_after))

    def test_multithreaded_simulation_detects_conflicts_and_preserves_causality(self) -> None:
        events, conflicts = run_simulation()
        self.assertEqual(len(events), 11)
        by_id = {e.event_id: e for e in events}

        # P0.e2 sends to P1.e1 -> P0.e2 must strictly happen before P1.e1
        self.assertTrue(happens_before(by_id["P0.e2"].vector, by_id["P1.e1"].vector))
        self.assertGreater(by_id["P1.e1"].lamport, by_id["P0.e2"].lamport)

        # P0.e1 and P2.e1 are independent local writes -> MUST be concurrent (||)
        self.assertTrue(is_concurrent(by_id["P0.e1"].vector, by_id["P2.e1"].vector))
        self.assertTrue(
            any(
                {a.event_id, b.event_id} == {"P0.e1", "P2.e1"}
                for a, b in conflicts
            )
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
