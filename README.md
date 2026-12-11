# Dark Factory — BAND 멀티에이전트 공장

Starfield Labs **Dark Factory Hackathon** (2026-12-15 02:00 ~ 12-22 02:00 KST) 사전 준비 저장소입니다.
과제는 킥오프 이틀 전에 공개되고 모든 팀이 같은 과제를 받습니다. 그때까지는 **과제와 무관하게** 동작하는
공장의 구조 — 좌석, 권한, 인계 규칙, 검증 루프 — 를 준비합니다.

> 규정상 **좌석 mandate에 과제별 내용을 넣으면 실격**입니다. 이 저장소의 mandate는 의도적으로 일반적이며,
> 과제가 공개되어도 mandate는 그대로 두고 앱 코드만 바꿉니다.

## 지금 상태 (2026-12-11)

| 항목 | 상태 |
| --- | --- |
| Starfield Labs 사전 등록 | 완료 (GitHub @gongback-lab 연동, 898명) |
| BAND Desktop 3좌석 방 | **미완 — 사람 손 필요** (BAND Desktop은 데스크톱 앱, 이 작업 환경에서 실행 불가) |
| 좌석 mandate 3종 | 작성 완료 (`seats/`) |
| FACTORY.md | 작성 완료 |
| 인계·검증 루프 | 로컬 dry-run으로 동작 확인 (`runner/factory.py`) |
| 컨테이너 빌드 | Dockerfile 작성, 네트워크 없이 실행되는 구조 |

## 공장 구조

```
사용자(감독) ── 과제 ──▶ planner ── 계획/분해 ──▶ builder ── 구현 ──▶ verifier ── 검증/반려 ──▶ planner
                            ▲                                              │
                            └──────────── 반려 사유와 함께 재계획 ◀────────┘
```

- **planner** — 과제를 검증 가능한 단위로 쪼개고, 완료 조건을 먼저 씁니다. 코드를 쓰지 않습니다.
- **builder** — 계획의 한 단위만 구현합니다. 테스트 없이 "완료"를 선언할 수 없습니다.
- **verifier** — 계획의 완료 조건과 테스트 결과로만 판정합니다. 반려할 때는 재현 가능한 사유를 씁니다.

세 좌석은 서로의 대화를 볼 수 있지만, 권한은 다릅니다. builder는 verifier의 판정을 덮어쓸 수 없고,
planner는 완료 조건을 사후에 낮출 수 없습니다.

## 로컬 dry-run

BAND 방을 만들기 전에 인계 프로토콜만 먼저 검증합니다. 모델 없이, 정해진 과제에 대해
세 좌석이 실제로 파일을 주고받고 검증에서 반려되는지 확인합니다.

```bash
python runner/factory.py --task tasks/example_task.yaml --workspace /tmp/factory-run
```

출력: `plan.yaml`, `build/`, `verification.json`, `room.jsonl`(좌석 간 메시지), `report.md`.

## 다음 단계

1. BAND Desktop 설치·로그인 후 방 생성, 좌석 3개에 `seats/*.md` mandate 등록. (사람이 데스크톱에서)
2. 12-15 02:00 킥오프 참석, 과제와 채점 가중치 확인.
3. 과제 공개 즉시 `app/`만 교체하고, mandate는 그대로 둔 채 첫 사이클을 돌립니다.
4. 방 녹화를 켠 상태로 전체 실행 — **방 녹화 없는 영상은 실격**입니다.
