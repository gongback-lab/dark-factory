# 한상 님 PC 셋업 — Dark Factory 실행 준비

이 문서는 **한상 님 PC에서만 할 수 있는 일**만 담았습니다. 저장소 골격(`README.md`,
`FACTORY.md`, `mandates/` 3종), 실행 텍스트, 단계별 감사표는 이미 이 저장소에 들어 있습니다.

마감: **2026-12-22(화) 02:00 KST**. 남은 6일.

## 0. 먼저 정할 것 (5분)

| 결정 | 기본값(무료) | 바꿀 때 |
|---|---|---|
| 좌석 3개의 모델 | OpenCode + OpenCode Zen 무료 모델 (호스팅, 카드 불필요) | 유료 1좌석(Claude Code 등)을 넣으면 성적이 크게 달라질 수 있음 — 비용은 한상 님 결정 |
| 좌석 이름 | `Planner`, `Builder`, `Reviewer` **정확히 이 이름** | 이름을 바꾸면 `mandates/` 파일명도 같이 바꿔야 게이트1 통과 (`planner.md`처럼 소문자·구두점 제거 이름) |

> 무료 Gemini CLI 경로는 2026-06-18에 종료되었습니다(개인 구글 계정 로그인 불가). 지금 무료로
> 돌아가는 것은 **OpenCode(무료 모델)** 또는 **Antigravity CLI**입니다. OpenCode 쪽이 BAND
> Desktop에서 가장 설정이 단순합니다.

## 1. BAND

1. `app.band.ai`에서 무료 계정 생성(카드 불필요).
2. **BAND Desktop** 설치 (macOS / Windows / Linux). 이벤트 페이지의 "Download BAND Desktop".
3. 앱에서 로그인 → 방 하나 생성. 방 이름 예: `Exposure`.

## 2. 코딩 에이전트 설치·로그인

1. **OpenCode** 설치 (BAND Desktop 설정의 Integrations에서 "Install"을 누르면 벤더 다운로드 페이지로 이동).
2. 터미널에서 OpenCode를 한 번 실행해 로그인하고, `/models`로 **무료 모델 목록**을 확인합니다.
   `mandates/`에 적어 둔 기본값은 다음과 같으니, 실제 목록에 있는 id로 맞춰 주세요.
   - Planner: `opencode/big-pickle`
   - Builder: `opencode/deepseek-v4.1-flash-free`
   - Reviewer: `opencode/nemotron-3.5-lightning-free`
3. BAND Desktop → **Settings → Integrations → OpenCode 켜기**.

## 3. 파이썬·도커·하네스

```bash
# 1) 파이썬 3.12 이상 필요 (macOS 기본 python3는 3.9라서 안 됨)
python3.12 --version          # Windows: py -3.12 --version
docker --version              # Docker Desktop 실행 중이어야 함

# 2) 작업 폴더
mkdir -p ~/band-work && cd ~/band-work
git clone https://github.com/band-ai/starfield-buildathon-2026.git

# 3) 하네스 환경
cd starfield-buildathon-2026
python3.12 -m venv .venv
. .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r harness/requirements.txt
python -m playwright install chromium     # Linux는 --with-deps chromium
python -m harness --help
```

> **Windows**: 위 명령은 WSL2에서 하는 편이 안전합니다. 다만 BAND Desktop 좌석은 Windows
> 경로에서 움직이므로, 저장소를 `C:\Users\<이름>\band-work`에 두고 **WSL에서는
> `/mnt/c/Users/<이름>/band-work`** 로 접근하면 좌석과 하네스가 같은 파일을 봅니다. 빌드가
> 느리면 WSL 안(`~/band-work`)으로 옮기고 좌석 작업 폴더를 `\\wsl.localhost\Ubuntu\home\<이름>\band-work\result`
> 로 지정해도 됩니다.

## 4. 결과 저장소 준비

이 저장소(`dark-factory`)가 결과 저장소입니다. GitHub에 **공개**로 push한 뒤 그 URL을 PC로 클론합니다.

```bash
cd ~/band-work
git clone https://github.com/<계정>/<저장소>.git result
cd result && ls      # README.md FACTORY.md mandates/ scripts/ docs/ 만 있어야 정상
```

- `stage-1/`~`stage-4/` 폴더는 **좌석들이 만듭니다.** 미리 만들지 마세요(빈 폴더는 게이트3에서
  "빌드는 되는데 서비스가 없음"으로 떨어집니다).
- `room.json`은 실행이 끝난 뒤 BAND 콘솔에서 받아 커밋합니다.

## 5. 좌석 3개 만들기 (핵심)

같은 방 안에서 **New local agent**로 3개를 만듭니다.

| 항목 | 값 |
|---|---|
| 이름 | `Planner` / `Builder` / `Reviewer` |
| Runtime | OpenCode |
| Model | 위 2단계에서 확인한 무료 모델 (좌석마다 다르게) |
| Where | **This device**, `Direct host workspace` 모드 (샌드박스 아님) |
| Working directory | **결과 저장소 절대경로** (예: `C:\Users\hansang\band-work\result`) |
| 승인 정책(Advanced) | **Allow automatically** — 무인 실행이 git/docker/pytest를 스스로 돌려야 합니다 |

각 좌석의 mandate는 파일 내용을 **그대로** 붙여넣습니다:

- `@Planner` ← `mandates/planner.md`
- `@Builder` ← `mandates/builder.md`
- `@Reviewer` ← `mandates/reviewer.md`

붙여넣은 뒤 각 mandate 맨 위 세 줄(`Harness:`, `Model:`, `Effort:`)이 **그 좌석이 실제로 도는
하네스·모델과 일치하는지** 반드시 고쳐 주세요. 게이트1은 `Model:` 줄의 존재만 보지만, 심사는
`usage.json`·`FACTORY.md`의 모델과 대조합니다.

## 6. 배선 확인 (게이트2 예행)

좌석이 서로 `@handle`로 말이 닿는지 먼저 확인합니다. 실패하면 나중에 room.json에서
게이트2가 떨어집니다.

1. 방에서 `@Planner`에게: `@Builder 한 줄로 인사하고 작업 폴더 절대경로를 알려줘`
2. `@Builder`가 답하는지 확인 → `@Builder`에게 `@Reviewer 너의 mandate 첫 줄을 알려줘`
3. 서로 **양방향**으로 `@`가 오갔으면 성공.

## 7. 예행연습(권장, 30~60분)

실전 방에서 돌리기 전에 `challenges/toy/`로 루프를 한 번 돌려 보면, 좌석이 실제로 커밋을
남기고 리뷰가 반려를 하는지 값싸게 확인할 수 있습니다.

주의 — **실전 제출 방에는 연습 기록이 섞이면 안 됩니다.**

- 연습은 **별도 방 + 별도 연습 저장소**에서 합니다.
- 제출용 실행은 **새 방**, **새 결과 저장소**, 그리고 **좌석의 저장 메모리(공유 메모리)를 비운
  상태**로 시작합니다. 연습에서 쌓인 메모리는 심사위원이 방에서 볼 수 없는 "사람 입력"으로
  간주되어 자율성 점수를 깎습니다.

## 셋업 체크리스트

- [ ] BAND 계정 + BAND Desktop 로그인
- [ ] OpenCode 설치·로그인, 무료 모델 id 확인
- [ ] Python 3.12 + Docker Desktop 동작, `python -m harness --help` 출력 확인
- [ ] 결과 저장소 공개 repo로 push → PC에 클론
- [ ] 좌석 3개(Planner/Builder/Reviewer), 같은 방, 결과 저장소 경로, 승인 자동
- [ ] mandate 3종 붙여넣기 + `Harness:`/`Model:` 3줄 실제값으로 수정
- [ ] `@handle` 양방향 왕복 확인
- [ ] `bash scripts/preflight.sh ~/band-work/starfield-buildathon-2026 .` → 실패 0
