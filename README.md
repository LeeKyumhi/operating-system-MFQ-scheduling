# MFQ 스케줄링 시뮬레이터

준비 큐 3개를 쓰는 MFQ(Multi-level Feedback Queue) CPU 스케줄링을 Python으로 구현했습니다.
프로세스의 도착 시간과 실행 시간을 입력하면 Gantt chart, Turnaround Time(TT), Waiting Time(WT)을 출력합니다.

대학 운영체제 수업(2022-2학기)의 개인 과제입니다.

## 스케줄링 규칙

| 큐 | 기법 | Time quantum |
|---|---|---|
| Q0 | Round Robin | 2 |
| Q1 | Round Robin | 4 |
| Q2 | SPN (Shortest Process Next) | 없음 (끝날 때까지 실행) |

```mermaid
flowchart LR
    A[도착] --> Q0[Q0: RR 2]
    Q0 -->|시간을 다 씀| Q1[Q1: RR 4]
    Q1 -->|시간을 다 씀| Q2[Q2: SPN]
    Q0 --> E[종료]
    Q1 --> E
    Q2 --> E
```

- 새 프로세스는 항상 Q0으로 들어갑니다.
- Q0이 비어야 Q1을, Q0과 Q1이 모두 비어야 Q2를 실행합니다.
- 주어진 시간을 다 쓰고도 끝나지 않으면 한 단계 아래 큐로 내려갑니다.

과제에 정해져 있지 않아 직접 정한 가정은 다음과 같습니다.

- 실행 중에 새 프로세스가 도착해도 중간에 빼앗지 않습니다. 다음 프로세스를 고를 때 우선순위를 확인합니다.
- Q2에서 남은 시간이 같으면 먼저 들어온 프로세스를 실행합니다.
- 문맥 교환 시간은 0입니다.
- 실행할 프로세스가 없으면 다음 도착 시각까지 CPU가 쉽니다.

## 실행 방법

Python 3.9 이상이면 되고, 외부 라이브러리는 필요 없습니다.

```bash
python3 mfq_scheduling.py samples/sample1.txt
python3 mfq_scheduling.py samples/*.txt
python3 -m unittest
```

### 입력 형식

첫 줄은 프로세스 수, 다음 줄부터는 `번호 도착시간 실행시간`입니다.

```
3
1 0 5
2 5 7
3 6 5
```

### 출력 예시 (sample1)

막대의 숫자는 실행 중인 큐 번호이고, `.`은 준비 큐에서 기다리는 시간입니다.

```
Gantt chart (숫자: 실행 중인 큐, .: 대기)
P1 |00111            |
P2 |     00..1111...2|
P3 |      .00....111 |

 PID   AT   BT   FT   TT   WT
   1    0    5    5    5    0
   2    5    7   17   12    5
   3    6    5   16   10    5

평균 TT: 9.00
평균 WT: 3.33
```

AT는 도착, BT는 실행, FT는 종료 시각입니다. `TT = FT - AT`, `WT = TT - BT`로 계산합니다.

## 실행 결과

| 입력 | 프로세스 수 | 평균 TT | 평균 WT |
|---|---:|---:|---:|
| sample1 | 3 | 9.00 | 3.33 |
| sample2 | 4 | 13.75 | 8.00 |
| sample3 | 3 | 10.67 | 6.00 |
| sample4 | 5 | 20.20 | 14.60 |

## 구현

| 함수 | 하는 일 |
|---|---|
| `read_processes` | 입력 파일을 읽고 형식을 검사 |
| `schedule` | 스케줄링을 실행하고 실행 구간 목록을 반환 |
| `format_result` | Gantt chart와 TT·WT 표를 문자열로 정리 |

`schedule`은 현재 시각(`time`)을 기준으로 다음을 반복합니다.

1. 지금까지 도착한 프로세스를 Q0에 넣습니다.
2. Q0, Q1, Q2 순서로 비어 있지 않은 큐에서 프로세스를 하나 꺼냅니다.
3. 정해진 시간만큼 실행하고 시각을 옮깁니다.
4. 끝났으면 종료 시각을 적고, 남았으면 아래 큐에 넣습니다.

## 파일 구조

```
mfq_scheduling.py        스케줄러
test_mfq_scheduling.py   테스트
samples/                 입력 예시
original/                제출 당시 Jupyter Notebook
```
