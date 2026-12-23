import random
import tempfile
import unittest
from pathlib import Path

from mfq_scheduling import Process, read_processes, schedule

SAMPLES = Path(__file__).parent / "samples"


def run(*rows):
    processes = [Process(*row) for row in rows]
    timeline = schedule(processes)
    return processes, [(s.pid, s.queue, s.start, s.end) for s in timeline]


class ScheduleTest(unittest.TestCase):

    def test_도착하지_않은_프로세스는_실행하지_않는다(self):
        # sample1: P2는 5초에 도착하므로 그 전에는 P1만 실행됩니다.
        processes, timeline = run((1, 0, 5), (2, 5, 7), (3, 6, 5))
        self.assertEqual(timeline[:2], [(1, 0, 0, 2), (1, 1, 2, 5)])
        self.assertEqual([p.turnaround for p in processes], [5, 12, 10])
        self.assertEqual([p.waiting for p in processes], [0, 5, 5])

    def test_실행할_프로세스가_없으면_쉰다(self):
        _, timeline = run((1, 0, 1), (2, 10, 1))
        self.assertEqual(timeline, [(1, 0, 0, 1), (2, 0, 10, 11)])

    def test_새로_도착하면_Q1보다_Q0를_먼저_실행한다(self):
        _, timeline = run((1, 0, 10), (2, 3, 2))
        self.assertEqual(timeline, [(1, 0, 0, 2), (1, 1, 2, 6), (2, 0, 6, 8), (1, 2, 8, 12)])

    def test_Q2는_남은_시간이_짧은_프로세스부터_실행한다(self):
        _, timeline = run((1, 0, 12), (2, 0, 9), (3, 0, 7))
        self.assertEqual([(pid, end - start) for pid, queue, start, end in timeline if queue == 2],
                         [(3, 1), (2, 3), (1, 6)])

    def test_무작위_입력에서도_실행_규칙을_지킨다(self):
        rng = random.Random(0)
        for _ in range(500):
            rows = [(i + 1, rng.randint(0, 20), rng.randint(1, 15)) for i in range(rng.randint(1, 7))]
            processes, timeline = run(*rows)
            for before, after in zip(timeline, timeline[1:]):
                self.assertLessEqual(before[3], after[2])
            for p in processes:
                mine = [s for s in timeline if s[0] == p.pid]
                self.assertEqual(sum(end - start for _, _, start, end in mine), p.burst)
                self.assertGreaterEqual(mine[0][2], p.arrival)
                self.assertEqual([queue for _, queue, _, _ in mine], list(range(len(mine))))
                self.assertGreaterEqual(p.waiting, 0)


class ReadProcessesTest(unittest.TestCase):

    def test_샘플은_모두_읽을_수_있다(self):
        counts = [len(read_processes(path)) for path in sorted(SAMPLES.glob("*.txt"))]
        self.assertEqual(counts, [3, 4, 3, 5])

    def test_프로세스_수가_다르면_거부한다(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "wrong.txt"
            path.write_text("3\n1 0 3\n2 2 5\n3 3 7\n4 5 8\n")
            with self.assertRaises(ValueError):
                read_processes(path)


if __name__ == "__main__":
    unittest.main()
