"""3단계 MFQ(Multi-level Feedback Queue) 스케줄링 시뮬레이터

사용법: python3 mfq_scheduling.py samples/sample1.txt [파일 ...]
"""
import sys
from collections import deque
from dataclasses import dataclass

Q0_QUANTUM = 2
Q1_QUANTUM = 4


@dataclass
class Process:
    pid: int
    arrival: int
    burst: int
    remaining: int = 0
    finish: int = 0

    def __post_init__(self):
        self.remaining = self.burst

    @property
    def turnaround(self):
        return self.finish - self.arrival

    @property
    def waiting(self):
        return self.turnaround - self.burst


@dataclass
class Slice:
    """CPU를 한 번 차지한 구간입니다."""
    pid: int
    queue: int
    start: int
    end: int


def read_processes(path):
    """첫 줄은 프로세스 수, 다음 줄부터는 '번호 도착시간 실행시간'입니다."""
    with open(path, encoding="utf-8") as f:
        rows = [list(map(int, line.split())) for line in f if line.strip()]
    if not rows or len(rows[0]) != 1:
        raise ValueError(f"{path}: 첫 줄에는 프로세스 수만 적어야 합니다")
    count, rows = rows[0][0], rows[1:]
    if count != len(rows):
        raise ValueError(f"{path}: 첫 줄은 {count}개인데 프로세스는 {len(rows)}개입니다")
    for row in rows:
        if len(row) != 3 or row[1] < 0 or row[2] <= 0:
            raise ValueError(f"{path}: 잘못된 프로세스 정보입니다: {row}")
    if len({row[0] for row in rows}) != count:
        raise ValueError(f"{path}: 프로세스 번호가 겹칩니다")
    return [Process(*row) for row in rows]


def schedule(processes):
    """프로세스의 finish를 채우고, 실행 구간(Slice) 목록을 돌려줍니다."""
    not_arrived = deque(sorted(processes, key=lambda p: (p.arrival, p.pid)))
    q0, q1, q2 = deque(), deque(), []
    timeline = []
    time = 0

    while not_arrived or q0 or q1 or q2:
        # 지금까지 도착한 프로세스만 Q0에 넣습니다.
        while not_arrived and not_arrived[0].arrival <= time:
            q0.append(not_arrived.popleft())

        # 위쪽 큐가 비어 있을 때만 아래쪽 큐를 봅니다.
        if q0:
            process, queue, next_queue = q0.popleft(), 0, q1
            run = min(Q0_QUANTUM, process.remaining)
        elif q1:
            process, queue, next_queue = q1.popleft(), 1, q2
            run = min(Q1_QUANTUM, process.remaining)
        elif q2:
            # SPN: 남은 시간이 가장 짧은 프로세스를 끝까지 실행합니다. 같으면 먼저 들어온 쪽입니다.
            process, queue, next_queue = min(q2, key=lambda p: p.remaining), 2, None
            q2.remove(process)
            run = process.remaining
        else:
            # 실행할 프로세스가 없으면 다음 도착 시각까지 CPU가 쉽니다.
            time = not_arrived[0].arrival
            continue

        timeline.append(Slice(process.pid, queue, time, time + run))
        time += run
        process.remaining -= run
        if process.remaining == 0:
            process.finish = time
        else:
            next_queue.append(process)

    return timeline


def format_result(processes, timeline):
    end = max(s.end for s in timeline)
    width = max(len(str(p.pid)) for p in processes)
    lines = ["Gantt chart (숫자: 실행 중인 큐, .: 대기)"]
    for p in processes:
        row = ["." if p.arrival <= t < p.finish else " " for t in range(end)]
        for s in timeline:
            if s.pid == p.pid:
                row[s.start:s.end] = str(s.queue) * (s.end - s.start)
        lines.append(f"P{p.pid:<{width}} |{''.join(row)}|")

    lines.append("")
    lines.append("실행 순서: " + " -> ".join(f"P{s.pid}(Q{s.queue}) {s.start}-{s.end}" for s in timeline))
    lines.append("")
    lines.append(f"{'PID':>4}{'AT':>5}{'BT':>5}{'FT':>5}{'TT':>5}{'WT':>5}")
    for p in processes:
        lines.append(f"{p.pid:>4}{p.arrival:>5}{p.burst:>5}{p.finish:>5}{p.turnaround:>5}{p.waiting:>5}")
    count = len(processes)
    lines.append("")
    lines.append(f"평균 TT: {sum(p.turnaround for p in processes) / count:.2f}")
    lines.append(f"평균 WT: {sum(p.waiting for p in processes) / count:.2f}")
    return "\n".join(lines)


def main(paths):
    if not paths:
        print(__doc__.strip())
        return 1
    for path in paths:
        try:
            processes = read_processes(path)
        except (OSError, ValueError) as e:
            print(f"입력 오류: {e}", file=sys.stderr)
            return 1
        timeline = schedule(processes)
        print(f"=== {path} ===")
        print(format_result(processes, timeline))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
