# 실행 플레이북 — 디스패치부터 제출까지

실행 자체는 **딱 한 번의 사람 입력**으로 끝납니다. 그 뒤로는 손대지 않는 것이 채점 대상입니다.

## 0. 일정 (남은 6일)

| 날짜 | 할 일 |
|---|---|
| 12-15(화) | PC 셋업, 배선 확인, (권장) toy 예행 |
| 12-16(수) | 실전 방 개시 → stage 1 완료(`claimed stage: 1`) |
| 12-17~18 | stage 2 (`claimed stage: 2`) — 대시보드까지 |
| 12-19~20 | stage 3 (의존성·과거 조회), 가능하면 stage 4 |
| 12-21(월) | 방 다운로드 → `room.json`, `usage.json`, FACTORY 비용표, 영상, 발표자료, 제출 |
| 12-22(화) 02:00 KST | **마감** (제출은 12-21 17:00 UTC에 잠깁니다) |

> 늦게 시작한 단계는 **이전 폴더를 깨지 않는 것**이 우선입니다. 체인 점수라서 stage-2가
> 깨지면 stage-3·4가 통째로 0점이 됩니다.

## 1. 디스패치 (사람 입력은 여기까지)

`docs/room-dispatch.en.md`의 **A안**(4단계 한 번에)을 `@Planner`에게 붙여넣습니다. 그 전에
`<WORKSPACE>`, `<CHALLENGE>`, `<RESULT>` 세 값을 실제 절대경로로 바꿉니다.

그 다음부터:

- 좌석이 질문해도 **대답하지 않습니다.** "네", "좋아 계속" 한 마디도 스티어링입니다.
- 실패 로그를 붙여넣지 않습니다. 고칠 방법을 알려주지 않습니다.
- 같은 단계를 두 번 디스패치하지 않습니다(리런).
- `<RESULT>/stage-N/`에 직접 파일을 만들거나 고치지 않습니다 — 손으로 쓴 코드는 인정되지 않고,
  오히려 감점·실격 사유가 됩니다.

## 2. 방 녹화

- BAND Desktop의 방 화면에서 녹화를 켜고, 디스패치부터 최종 보고까지 한 번에 담습니다.
- 영상(≤5분)은 **공장이 일하는 장면**이어야 합니다: 방 화면, 좌석 간 인계, 그 결과물.
  슬라이드 쇼는 인정되지 않습니다.

## 3. 단계별 검증 (좌석이 스스로 합니다)

Reviewer 좌석이 `python -m harness run ...`을 돌리도록 mandate에 적혀 있습니다. 사람이 직접
확인하고 싶을 때만:

```bash
cd ~/band-work/starfield-buildathon-2026 && . .venv/bin/activate
bash <결과저장소>/scripts/stage-check.sh . <결과저장소> 1            # 개발 중(host 모드)
bash <결과저장소>/scripts/stage-check.sh . <결과저장소> 1 isolated   # 최종(심사와 동일)
```

읽는 법:

- 마지막 두 줄 `highest contiguous stage` / `claimed stage`만 봅니다.
- `stage-N/`은 **`claimed stage: N`** 이어야 합니다.
- `stage-N/`이 다음 단계 스위트까지 통과하면 **아무것도 주장하지 못합니다**(나중 답을 앞 폴더에
  넣은 것으로 간주). 그래서 이전 폴더는 건드리지 않습니다.
- 한 번의 실행 결과는 새 폴더에만 저장됩니다(덮어쓰지 않음). 실패 로그는 버리지 마세요.
- **체크는 동시에 두 개 돌리지 않습니다** — 머신이 과부하되면 타이밍으로 실패합니다.

## 4. 실행이 끝난 뒤 (제출 준비)

### 4-1. 방 다운로드 → `room.json`

1. BAND Desktop에서 방 열기 → 우측 상단 `⋮` → **Open in Band** (콘솔의 Sessions로 열림).
2. 콘솔에서 다시 `⋮` → **Download → Download full session** (**filtered 아님**).
3. 받은 파일을 **이름만** `room.json`으로 바꿔 결과 저장소 루트에 넣고 커밋합니다(내용 수정 금지).
   - 단계마다 방을 나눴다면 `room-1.json`~`room-4.json`.
   - 공개 저장소이므로 커밋 전에 열어 보고, 자격증명이 보이면 **그 값은 회전(rotate)** 시킨 뒤
     `[REDACTED]`로 바꿉니다(그냥 지우는 것으로는 이미 공개된 것이 되돌아오지 않습니다).

### 4-2. `usage.json`

```bash
cd ~/band-work/starfield-buildathon-2026 && . .venv/bin/activate
python -m harness usage ~/band-work/result --out ~/band-work/result/usage.json
```

Claude Code·Codex 세션 로그만 읽습니다. OpenCode 좌석이면 파일이 비거나 일부만 담기므로,
모델·토큰·비용은 `FACTORY.md` 6절 표에 직접 적습니다(무료 티어면 `$0`).

### 4-3. `FACTORY.md` 비용·시간 표 채우기

`## 6. Cost and time`의 `_filled ..._` 자리를 실제 값으로 바꿉니다:

- 첫 좌석 메시지 → 최종 보고까지 걸린 시간 (`room.json`의 첫/마지막 `insertedAt` 차이)
- 완료한 단계 수, 반려가 실제로 바꾼 횟수

### 4-4. 검증 (필수)

```bash
# 새 클론에서 (작업 폴더에서는 안 보이는 누락을 잡는 유일한 방법)
cd /tmp && git clone <저장소 URL> fresh && cd fresh
python -m harness check . --track exposure          # 게이트1·2·mandate 게이트4
# 그리고 각 폴더 build/RUN.md를 손으로 따라 실행 + 대시보드 화면 확인
```

`harness check`가 0 problem이어야 합니다. 남는 문제는 대개 셋 중 하나입니다:
`room.json` 없음 / `stage-1/`이 Dockerfile·RUN.md 없음 / mandate 이름이 좌석 이름과 불일치.

## 5. 제출

이벤트 페이지(로그인 상태)의 **Submit** 폼:

| 칸 | 준비물 |
|---|---|
| Team name / Project name | 예: `Hansang` / `Dark Factory` |
| Project description | 공장 구조 3~4문장 + 도달 단계 + 링크 |
| PDF presentation | 공장 설계·비용·잡아낸 실패·도달 단계 (제가 만들어 드릴 수 있습니다) |
| Demo video | ≤5분, 방 화면·인계·결과물 (YouTube 링크 또는 업로드) |
| GitHub repository | 공개 저장소 URL (판정 커밋이 마감 시점에 기록됨) |

마감 후 자동 채점(BAND) → 심사위원 채점 → 1월 첫째 주 발표(예정).

## 6. 바로 직전 최종 점검 (10분)

- [ ] `harness check` 0 problem (fresh clone에서)
- [ ] `stage-1/`이 `RUN.md`대로 새 컨테이너에서 뜨고 `/health`가 200
- [ ] 각 폴더 `--mode isolated` 실행에서 `claimed stage: N`
- [ ] `room.json`에 좌석 3명 + 양방향 `@handle` 왕복이 실제로 있음
- [ ] mandate 3종을 다시 읽고, **다른 과제 팀에게 줘도 말이 되는지** 확인 (과제 단어 0개)
- [ ] 저장소에 자격증명·개인키·토큰 없음
- [ ] `README.md`/`FACTORY.md`가 자리표시자가 아니라 실제 내용
- [ ] 영상이 방 화면을 실제로 담고 있음 (슬라이드 아님)
