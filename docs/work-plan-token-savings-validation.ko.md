# 전체 대화 토큰 절감 검증·개선 계획

초안 작성: 2026-11-30 · 최신 상태 확인: 2026-12-07
코드 기준 브랜치/커밋: `main` / `555ad72` (PR #42 v0.5.9 런타임 병합)
문서 이력 기준: `main` / `555ad72` (PR #42 병합까지의 계획 기록; 이 기록은 PR #43에서 갱신 예정)
상태: 진행 중 · 출시 판정 보류
목표: 문서 기능이 실행됐는지가 아니라, 사용자가 같은 품질의 답을 얻을 때 문서 관련 대화 전체 토큰이 실제로 줄었는지 호스트별로 확인한다.

이 문서는 자동 문서 처리의 미완료 작업을 한 항목씩 추적하는 기준 문서다. 코드 변경, 자동화 테스트, 실제 호스트 실행, 토큰 계측을 서로 다른 증거로 기록한다. 테스트 통과만으로 실제 사용이나 절감을 완료 처리하지 않는다.

## 판정 규칙

- `[x]` 완료: 해당 항목의 완료 기준을 명시한 증거가 있고, 증거 위치와 실행 조건을 기록했다.
- `[~]` 부분 완료: 코드나 자동화 테스트는 있으나 실제 호스트·입력 조건·정량 기준 중 하나 이상이 검증되지 않았다.
- `[ ]` 미완료: 구현 또는 필수 검증이 남았다.
- `미측정`: 현재 자료로 결론을 내릴 수 없다. 절감으로 간주하지 않는다.
- 실험 결과는 호스트/버전/모델/권한/설정/문서/대화 ID를 기록한다. 단일 실행은 참고값이며, 조건별 최소 3회 반복 후 중앙값과 범위를 제시해야 최종 비교에 쓴다. OpenCode는 수정 후 3쌍 10턴 시험에서 사용량 감소를 관찰했으나 synthetic 문서 1개에 한정한다. Codex 신규 A/C pilot은 검색 근거 누락과 잘못된 citation이 있어 절감 성공 표본으로 세지 않는다.
- 답변이 틀리거나 기한·예외·표의 조건을 놓친 실행은 토큰 절감 성공으로 계산하지 않는다.

## 현재 판정

| 계획 | 현재 상태 | 확인된 내용 | 남은 핵심 검증 |
|---|---|---|---|
| 1. 자동 실행 누락 지점 | `[~]` | OpenCode 숨은 MCP 자동 등록 제거와 PR #39 같은 근거 재주입 차단이 main에 병합됐다. 실제 실행 중 OpenCode 2.4.4에서 전역 GitHub TokenSaver plugin 설정이 로드되고 MCP 서버 0개인 상태로 `tokensaver_docs_context` 호출까지 확인했다. PR #40은 Codex 검색 관련성을 수정하고 runtime 오류 시 원문 직접 읽기로 우회하지 않도록 지침을 추가해 main `9074a68`에 병합됐다. | v0.5.9 prerelease가 main 병합 후 공개 발행됐고, Codex macOS ARM64 bootstrap URL에서 302→200 및 실제 ZIP 공개 체크섬 일치를 확인했다. v0.5.8 runtime bootstrap 404는 이 배포 경로에서 해소됐다. 실제 Codex/OpenCode 설치·신뢰 UI와 일반 문서 대화는 아직 검증해야 한다. Codex 사용량 제한 때문에 A/C 비용 반복은 미완료이며 Codex desktop trust UI도 남았다. |
| 2. 사용자 행동별 처리 | `[~]` | OpenCode에서 U2 비교, U3 후속, U4 요약, U5 새 대화 검색, U6 편집을 실제 모델로 실행했다. Codex에서 U1/U3/U5/U6 주요 경로를 실기했다. | Codex U2/U4, 호스트별 반복, 복잡 PDF/실사용 문서는 남았다. |
| 3. 원문 최초 전달 시점 | `[~]` | OpenCode prompt hook 경계 테스트와 Codex 실제 UserPromptSubmit 근거 입력이 있다. | 실제 host 최종 request의 고정 안내·evidence 중복/토큰 경계를 완전히 관측하지 못했고, Codex 데스크톱 첨부는 미측정이다. |
| 4. 원본 1회 보관·질문별 전송량 | `[~]` | OpenCode 수정 코드의 동일 환경 3쌍 10턴 A/C에서는 중앙값 총량이 A 214,280, C 140,359로 C가 34.5% 낮았고 30/30 답변·citation이 맞았다. Codex 신규 1쌍은 A의 VAT citation 3건이 틀리고 C 첫 환불 질문은 근거가 없어 실패했다. PR #40에서 원인을 수정했고 전체 396 테스트, Python matrix 12개, native 3개 플랫폼이 통과해 main `9074a68`에 병합됐다. 수정 후 Codex 실기는 7턴까지 답/citation은 맞았지만 사용량 제한으로 중단됐다. | OpenCode는 Orca 실사용 및 다른 문서/모델 범위가 남았다. Codex는 사용량이 허용될 때 새 runtime으로 A/C 독립 3쌍·10턴을 실행해 정확도와 실제 전체 usage를 다시 측정하고, 호스트 안내·plugin 안내·evidence·도구 이력을 분리해야 한다. |
| 5. 모델·이미지 선택 | `[~]` | 이미지 `save-path`는 실제 CLI에서 AI 호출 0회, 원본 이미지 보존과 Markdown 경로 기록을 통과했다. | 실제 OpenCode/Codex 비전 미지원 모델 선택 UI, 별도 reader 합산 비용 및 정확도 시험은 남았다. |
| 6. 출시 판정 | `[ ]` | PR #10/#11/#13, #15/#16, #18/#19/#21이 main에 병합됐다. PR #19 OpenCode 검증기 fail-closed 강화와 PR #21 Codex rollout lifecycle 검증 강화는 각 PR head의 6개 OS/Python matrix를 통과했고, PR #19/#21 native bundle도 세 플랫폼 모두 통과했다. PR #20·#22·#23·#24·#25·#28·#30은 병합 이력 및 검증 상태를 반영한 계획 문서 갱신이다. | 실제 Orca/OpenCode·Codex 흐름, A~D 반복 비용 원인 분석, Reader/이미지·Claude/Windows 실사용 검증이 남는다. 자동화 CI 통과는 제품 출시 판정이나 토큰 절감 증거가 아니다. |

PR #33 `9b2aa892101dd776932743ecd9cc34ba41596402`는 Codex hook의 non-executable `run.sh` 호출을 `sh` 경유로 수정했다. Python OS/Python matrix 12개와 native bundle Windows/macOS arm64/macOS x64 3개가 통과했다. macOS x64 첫 시도는 whisper.cpp clone 시 GitHub DNS 실패였고 재실행은 통과했다. PR #34 `1c7f5af84b3b8fccd628b824fd1be256da036045`는 이 CI/출시 판정을 문서화했다. Native v0.5.8 run [47252810590](https://github.com/winter0123/tokensaver-docs/actions/runs/47252810590)은 version validation 및 Windows/macOS arm64/macOS x64 번들 build, executable smoke, OpenCode integration, release archive validation을 통과하고 v0.5.8 draft를 만들었다. 자동화/native CI 결과는 실제 Codex plugin manager/모델 대화나 토큰 절감의 증거가 아니다.

## 남은 작업 실행 순서

이 표가 다음 작업의 기준이다. 한 단계를 완료 기준까지 끝내고 결과를 아래 날짜별 진행 로그와 상단 판정표에 반영한 뒤 다음 단계로 이동한다. 코드 테스트 통과와 실제 호스트·비용 검증을 서로 대체하지 않는다.

| 순서 | 작업 및 현재 상태 | 다음에 할 일 | 완료 기준 / 필요한 입력 |
|---|---|---|---|
| 1 | **v0.5.8 draft 전달 및 Codex 설치 확인** `[~]` PR #33 hook 수정과 3개 OS native CI가 통과했다. v0.5.8 tag/draft를 만들고 Codex arm64 archive checksum을 확인했다. `codex plugin add tokensaver-docs@tokensaver`로 local cache를 갱신한 뒤, Codex CLI 0.173.0에서 `gpt-6-luna`로 synthetic policy 첫 질문을 했다. 답은 “14 days after delivery” `[L2]`; archive 파일 11개. 사용량은 input 21,772 (cached 12,160), output 19, reasoning 0이다. | 두 CLI 실기는 `--dangerously-bypass-hook-trust`와 draft binary를 가리키는 임시 `TOKENSAVER_DOCS_RUNTIME_HOME`을 사용했다. 데스크톱 trust UI 및 공개 v0.5.8의 기본 runtime 자동 다운로드/설치는 검증하지 않았다. 공개 전 draft release 설치 및 smoke 절차를 완료한다. | 일반 설치·신뢰 뒤 Codex plugin이 공개 runtime을 bootstrap해 첫 문서 질문에 정확한 답·citation/archive를 내야 한다. 현재 CLI 1회는 hook/model 경로의 부분 통과이며 desktop UI·기본 bootstrap 통과나 토큰 절감 증거는 아니다. |
| 2 | **Codex 비용 역전 분석** `[~]` 기존 12월 1일 로그는 부적격이다. 12월 4일 동일 synthetic 문서·10문항 A/C 신규 실행은 검색 순위 결함으로 A 7/10, C 9/10이라 품질 게이트에 실패했다. 결함은 코드와 회귀 테스트에서 수정했으나, 수정 후 C는 Codex 사용량 한도 때문에 7턴에서 중단됐다. 전체 10턴 및 반복 비용 표본은 아직 없다. | Codex 사용량이 다시 허용될 때 수정된 runtime으로 같은 10문항 A/C 세션을 다시 실행한다. 정상 종료·답/citation 품질을 확인하고 1/3/10턴 usage를 기록한다. 사용량 제한을 우회하거나 서로 다른 세션·기간을 이어 붙이지 않는다. 원시 rollout은 로컬에서만 처리한다. | A/C 각각 동일 환경·문서·모델·10턴 정상 종료 세션 3회 이상. 모든 답·citation 품질 게이트 통과, 중앙값·범위와 제외 사유 기록. 사용량 한도 해제 전에는 미완료로 유지한다. |
| 3 | **OpenCode 고정 비용 및 Orca smoke** `[~]` OpenCode 2.4.4 daemon은 실행 중이고 전역 config의 GitHub TokenSaver plugin을 실제 `tokensaver_docs_context` 호출로 확인했다. `opencode mcp list`는 서버 0개다. 이번 임시 프로젝트의 `hi`는 0-cost 모델 응답으로 돌아왔지만 glob/shell 도구를 불필요하게 사용하고 약 5.8초 뒤 “무엇을 하겠나” 응답했다. 문서 질문은 plugin tool이 실행되었으나 v0.5.8 runtime bootstrap이 404로 실패했다. 뒤이어 모델이 원문을 직접 읽어 답했으므로 archive/evidence 절감은 적용되지 않았다. | v0.5.8 draft release의 공개 bootstrap 실패를 먼저 해소한다. 이후 플러그인-only `hi`와 문서 질문을 Orca의 실제 사용자 UI에서 실행해 plugin loaded, MCP 0, runtime archive 성공, 정확한 citation, response time과 usage를 확인한다. | Orca UI에서 plugin-only 동작, 일반 대화 개입 없음, 첫 문서 보관·bounded evidence 정확도, `hi` 응답 및 3회 usage 중앙값/범위가 확인돼야 한다. CLI 임시 프로젝트는 Orca UI 검증을 대체하지 않는다. |
| 4 | **OpenCode 문서 누적 비용** `[~]` 같은 모델/버전/문서/질문 10개로 수정 후 독립 A/C 세 쌍을 완료했다. A usage 201,280/214,280/215,652(중앙값 214,280), C 140,359/144,833/124,816(중앙값 140,359). 쌍별 감소율 중앙값 32.4%(범위 30.3–42.1%). 각 조건 답·인용 30/30 정확. 단, C 첫 세션에서 관련 없는 관리 메모 excerpt 1개가 추가 전달됐다. 따라서 반복 결과는 유망하지만 관련 근거 정밀도·기타 흐름이 남아 출시 성공으로 판정하지 않는다. | 무관한 검색 excerpt의 선택 원인을 확인한다. 같은 근거 반복 질문, 새 쟁점, 원문 변경, 새 대화 재검색을 나눠 첫 요청부터 계측한다. U1~U6, Orca 실기, Codex 비교와 합쳐 출시 판정을 갱신한다. | 같은 근거 `[L<n>]`+내용 줄 재전송은 각 C 세션에서 0회였다. OpenCode A/C 10턴 세션 조건별 3회와 정답·citation 기준은 충족했다. PR #39 Python 12 matrix와 native macOS ARM64/Intel/Windows 3개 build가 모두 통과해 main `ca84d46`에 병합됐다. TokenSaver 연결군 전체 10턴 중앙 usage는 미연결군보다 34.5% 낮고, 세 쌍의 paired 감소율 중앙값은 32.4%다. 이 결과를 다른 모델/프로젝트/Orca UI로 일반화하지 않는다. |
| 5 | **U1~U6 호스트 흐름** `[~]` 여러 시나리오는 Codex/OpenCode에서 단일 실기했지만, 모든 행동의 반복 검증은 없다. | U1 첨부 사실 질문 → U2 두 문서/PDF 비교 → U3 같은 세션 후속 → U4 전체 요약·예외 → U5 조사 저장 후 새 대화 검색 → U6 기존 파일 편집 순으로 Codex와 OpenCode에서 실행한다. | 각 행동에서 호스트별 최소 3회, 정답·citation·예외·보관본·Markdown/이미지·호출 수를 기록한다. 편집은 불필요한 archive/reader 호출이 없는지 확인한다. 첨부 경로가 호스트에 노출되지 않는 경우는 지원으로 추정하지 말고 미측정/제약으로 기록한다. |
| 6 | **Reader·이미지·플랫폼 검증** `[~]` 이미지 save-path와 payload 추정은 확인했지만 실제 선택 UI, Reader 합산 비용, Claude/Windows 실사용은 남았다. | Reader 켬/끔의 동일 질문 품질·전체 비용을 비교한다. 비전 미지원 시 “모델 변경 / 이미지 저장 후 경로 표시” 선택을 실제 UI에서 확인한다. Claude Code와 Windows 설치·실행을 각 호스트에서 검증한다. | 기본 문서 질문은 별도 Reader를 불필요하게 부르지 않는다. Reader를 쓴다면 Reader+주 모델의 총비용과 정답 품질이 모두 기록돼야 한다. 이미지 원본/Markdown 경로 및 모델 선택 결과, OS별 설치 결과를 남긴다. |
| 7 | **출시 판정** `[ ]` | 1~6 단계 결과를 같은 지원 범위 기준으로 종합한다. 남은 실패는 지원 제한 또는 수정 작업으로 지정한다. | 호스트별 자동 처리 성공률, 정확도, 1/3/10턴 총사용량, 비문서 overhead, 설치/실패율, 반복 횟수·중앙값·범위가 있어야 한다. 답 품질을 유지하며 총량 감소가 반복 입증되지 않으면 출시 통과로 표시하지 않는다. |

### 다음 실행에 필요한 자료

- **Codex**: 조건을 식별할 수 있는 A~D 원시 Codex CLI rollout JSONL 또는 동일 조건의 새 독립 세션 자료가 필요하다. 2026-12-04 점검에서 로컬 2026-12-01 기록 18개 중 A-1/C-1 경로의 10턴 로그 각 1개를 찾아 분석했지만, TokenSaver 관련 표시가 없고 실제 프로세스 종료 코드와 답 품질을 로그만으로 입증할 수 없어 적격 표본으로 처리하지 않았다. 원시 로그는 로컬에서만 분석하고 공유용에는 redacted 집계 JSON만 남긴다. 데스크톱 실행은 정상 종료 코드/usage를 얻지 못하면 CLI 표본과 섞지 않는다.
- **OpenCode/Orca**: 이번 로컬 기본 설정의 `hi`는 OpenRouter 402 quota 오류로 끝났고, 무료 모델의 무플러그인 기준은 1회만 얻었다. 사용자 Orca 세션에서 업데이트된 TokenSaver 플러그인으로 실행한 일반 `hi`와 문서 질문 결과, provider/model, 응답시간·usage, 플러그인 및 MCP 로그가 여전히 필요하다. API 키와 개인 경로는 제거한다.
- **비용 통제**: 기존 Codex A/C 10턴 한 쌍이 이미 1.3–1.5M input tokens 규모였다. 같은 10턴 실험을 12회 즉시 반복하지 않는다. 실험 전 예상 사용량과 승인된 저비용 측정 방법을 정하고, pilot에서 답 품질·하네스가 확인된 후 확대한다.

## 현재까지의 토큰 측정과 해석

### Codex: 사용자가 질문별로 다시 나눈 실행 기록

| 체크포인트 | 미연결 | 연결·훅 허용 | 연결군 차이 |
|---|---:|---:|---:|
| 첫 질문 | 51,520 | 17,425 | 34,095 절약 |
| 두 번째 질문 1회 | 17,480 | 23,524 | 6,044 추가 |
| 7회 누적 | 157,008 | 159,736 | 2,728 추가, 누적 역전 구간 |
| 10회 누적 | 210,244 | 231,419 | 21,175 추가 |

이 기록에서는 2~10번째 질문에 양쪽 모두 문서 도구 호출이 없었다. 연결군 로그에 674자 문서 근거가 한 번 있었고, 별도로 22,550자 호스트 스킬/환경 안내가 기록된 것으로 사용자가 확인했다. 현재 저장소에는 이 원시 대화 로그와 각 문맥 구성 요소별 토큰 계측이 없다. 따라서 22,550자가 연결군의 6,000토큰/턴 차이를 설명하는지, 다른 스킬 목록·대화 이력·호스트 안내가 얼마를 차지하는지 아직 판정할 수 없다. 이 수치는 Codex용 동일 조건 대조 실험의 출발점으로 보존한다.

### Codex CLI: 10턴 단일 짝 비교 (2026-12-01)

| 조건 | 10턴 입력 합계 | 캐시 입력(입력 하위 분류) | 출력 합계 | 응답별 입력 중앙값 |
|---|---:|---:|---:|---:|
| A 미연결 | 1,548,374 | 1,168,256 | 4,803 | 164,742 |
| C 자동 hook/evidence | 1,333,684 | 977,024 | 1,749 | 143,425 |
| C-A | **-214,690 (-13.87%)** | -191,232 | -3,054 | — |

- 조건을 맞춘 synthetic `report.md` 1개, Codex CLI 0.172.0, `gpt-6-luna`, `workspace-write`, 같은 10개 실제 user turn으로 한 번씩 실행했다. 조건당 새 session 1개뿐이며 이는 사용량 방향을 확인하는 pilot이지 release sample이 아니다. 독립 3회 중앙값/범위 기준을 충족하지 않아 `[~]` 그대로 둔다.
- 모델 답변의 규칙 사실은 10개 질문 모두 맞았지만, line citation은 여러 turn에서 변환본 본문보다 +1행으로 출력됐다(예: 표준 기한의 실제 4행을 5행으로 인용). 따라서 연결군 품질은 인용 정확도 기준에서 실패로 처리해, 이 13.87%를 성공 절감률로 판정하지 않는다.
- 이를 고치기 위해 `knowledge.py` hook evidence에 정확한 1-based `[L<n>]` 라벨을 각 줄에 붙이고, 해당 라벨을 그대로 인용하라는 지침을 넣었다. 자동 테스트에서 첫 질문·두 문서 비교·후속 문서의 라벨을 확인했고, Codex 새 단일 질문 재시험은 `[L4]`를 정확히 인용했다. 비용 쌍 비교는 라벨 수정 전이므로 새 형식의 최종 비용은 미측정이다.
- 미연결군은 shell `rg`를 실제로 두 번 호출했다(첫 질문 및 세션 후속에서 이력 근거 재확인). 연결군은 열 차례 모두 Codex `command_execution`이 0회였고, hook가 archive evidence를 프롬프트에 넣었다. 원본/Markdown은 project archive에 한 번 생성됐다. 전체 집계 입력에는 Codex 기본 문맥/대화 이력/캐시가 포함되므로 약 21k tokens/turn 차이를 단일 TokenSaver component에 정확히 귀속하지 않는다.
- 실행 조건, 응답별 usage, 질문 응답, 도구 횟수는 이 계획 문서의 바로 아래 2026-12-01 Codex 비용 시험 기록과 임시 test JSONL에 있으며, 임시 JSONL은 저장소에 포함하지 않는다.

### OpenCode: 장문 Markdown 단일 첨부 실행

| 시험 | 미연결 10회 | 연결 10회 | 관측 절감 |
|---|---:|---:|---:|
| 단일 로컬 Markdown | 253,880 | 171,079 | 82,801 (32.6%) |

이 실행은 프로젝트 파일과 첨부 본문이 일치하는 Markdown 한 개였다. 다른 형식/다중 파일/프로젝트 밖 파일에 일반화하지 않는다. 같은 시험의 출시 기록에는 첫 질문 20,528→15,946, 3회 누적 61,923→41,876도 기록돼 있다. 입력·출력·추론·캐시 토큰을 합산했고 조건별 1회이므로 중앙값이 아니다.

세부 시험 조건과 기존 결과는 [출시 게이트 기록](../benchmarks/results/release-gates-2026-11-29.ko.md)을 참조한다. 이 계획의 후속 실험은 그 문서를 덮어쓰지 않고 실행 ID와 결과를 추가한다.

## 1. 자동 실행이 빠지는 지점

### 현재까지 된 것

- `[x]` Codex의 `knowledge.hook`에는 직접 경로가 포함된 문서 질문을 보관하고 제한 근거를 반환하는 로컬 경로가 있다.
- `[x]` Codex 경로 질문 훅의 단위 테스트가 있다: `tests/test_knowledge.py::test_first_question_hook_archives_and_supplies_evidence`.
- `[x]` OpenCode는 첨부 목록의 로컬 문서, 기존 파일 메타데이터, 본문 속 `<file name="…">` Markdown/HTML 표현을 처리한다. 복수 Markdown, 내용 불일치, 블록 사이에 지시문이 낀 경우를 검사하는 테스트가 있다: `tests/test_opencode_plugin.py::test_inline_attachment_supplies_archived_evidence_before_first_model_call`, `tests/test_model_plugin.py::test_v2_replaces_multiple_local_attachments_only_after_all_evidence_is_ready`.
- `[x]` 문서 변환 요청의 자동 라우팅 및 다른 변환기 지정 존중 테스트가 있다.

### 남은 작업

- `[~]` **Codex 설치 상태 코드·문서 기준선**: 기본 프로젝트 활성화는 훅을 등록하지 않고, `--codex-project-hooks`를 명시한 경우에만 `UserPromptSubmit`/`PreToolUse`/`Stop` 훅을 기록한다. 전용 단위 테스트와 설치 문서를 추가해 등록 상태와 호스트 신뢰/승인을 구분했다. 실제 Codex 새 설정 디렉터리에서 미설치·등록만·프로젝트 신뢰·훅 승인 상태를 각각 실행한 검증은 남아 있다.
- `[ ]` **첫 질문 유형별 실제 호스트 시험**: (a) 파일 첨부만, (b) 프로젝트 상대 경로, (c) 절대 경로, (d) 파일명 없는 문서 질문, (e) 변환 요청을 Codex와 OpenCode에서 각각 실행한다.
- `[ ]` 각 조건에서 답변 정확성, 원본 저장 여부, Markdown/이미지 파일 위치, 훅/MCP/플러그인 경로 호출, 실패 원인을 기록한다.
- `[~]` Codex 경로 훅의 단위 테스트를 프로젝트 상대경로·프로젝트 내부 절대경로·프로젝트 외부 경로 차단·경로 없는 첨부 질문까지 확장했다. 마지막 경우에는 훅이 첨부를 추측하지 않고 아무 근거도 추가하지 않는다.
- Codex `UserPromptSubmit` 공식 입력 스키마에는 `prompt`와 `cwd` 등이 있지만 별도 첨부 배열은 없다. `transcript_path`는 안정적인 인터페이스가 아니므로 이를 파일 첨부 발견의 근거로 사용하지 않는다. 파일 경로가 노출되지 않는 첨부 전용 첫 질문은 실제 Codex 앱에서 별도 검증해야 한다.
- `[ ]` 플러그인 지정을 하지 않은 일반 사용자 질문에서도 호스트가 실제로 해당 기능을 선택하는지 확인한다. 스킬 설명의 존재만으로 자동 실행 통과를 주지 않는다.
- `[~]` **실제 Codex 라우팅 재현 (2026-12-01)**: 임시 프로젝트에 현재 checkout의 marketplace skill과 합성 `policy.md`를 넣고, 제품명·도구명을 언급하지 않은 자연어 사실 질문을 `codex 0.172.0 exec --model gpt-6-luna --ignore-user-config`로 실행했다. 결과는 정확했지만 기록된 명령은 `rg --files`와 `nl -ba policy.md`뿐이고 TokenSaver CLI 호출은 0회였다. 총 입력 55,308, 출력 249이다. 이전 설치본 0.5.6 시험(입력 66,353)에서도 같은 우회가 관측됐지만, 서로 다른 단일 시험이고 환경 문맥이 같지 않으므로 비용 비교에는 사용하지 않는다.
- `[~]` marketplace skill 설명을 `ALWAYS use` 및 자동 라우팅 절차로 강화하고 패키지 회귀 테스트를 통과시켰다. 변경 후에도 Codex 실행은 CLI를 호출하지 않았으므로 문구 보강은 자동 라우팅 완료로 판정하지 않는다. 다음 순서로 실제 플러그인 훅 기반 경로를 검증한다. 훅 설치·신뢰·실행은 각각 분리해 기록한다. `UserPromptSubmit`에 첨부 목록이 없으므로 경로 없는 첨부 자동 발견은 해결됐다고 간주하지 않는다.
- `[~]` 위 재시험에서 기존 project hook과 현재 checkout CLI를 연결한 Codex 실제 실행은 원본을 `docs/tokensaver-docs/converted/`에 보관하고 archive 경로/근거를 생성했다. 단, 모델이 이어서 원본을 직접 열었으므로 “보관 후 원본 재독 방지”는 통과하지 않았다. 시험 설정은 이전 지시문 버전과 전역 marketplace skill이 함께 활성화돼 있었고, 후속 실행에서 구형 0.5.6 CLI 호출이 sandbox semaphore 오류를 내 모델이 원문으로 되돌아갔다. 최종 입력 220,859 / 출력 1,011 / reasoning 243으로 절감 실패이며, 설치 marketplace 비교나 A~D 반복치로 쓰지 않는다.
- `[~]` marketplace Codex manifest에 `UserPromptSubmit`과 `PreToolUse` 훅을 추가하고 macOS `sh`/Windows `commandWindows` 실행기를 넣었다. macOS launcher는 cold cache에서 문서·조사 단서를 포함한 `UserPromptSubmit`에만 런타임을 준비하고, 일반 대화와 cold-cache `PreToolUse`는 `{}`로 빠져나간다. 캐시가 생긴 뒤에는 같은 턴에서 근거를 제공한 출처를 Bash 명령으로 다시 열지 못하게 제한한다. 사용자가 전문을 요청하거나 편집하는 다음 턴에는 제한하지 않는다. Windows PowerShell은 대응 스크립트와 UTF-8 파이프를 구현했으나, 이 macOS 환경에는 PowerShell이 없어 Windows 실제 실행은 미측정이다.
- `[x]` marketplace hook package 검증: `./.venv/bin/python -m unittest tests.test_plugin_packages -v`에서 4개 통과. 새 회귀 테스트는 macOS cold-start 비문서 스킵, 문서 경로 라우팅, warm-cache 후속 프롬프트 전달, Codex manifest의 macOS/Windows 실행기 등록을 확인한다. 이는 Marketplace 설치/훅 신뢰 UI 검증이 아니다.
- `[~]` hook 출력에 archive 근거 우선 사용 및 원문/보관본 재열기 금지 지시를 추가했다. 단위 테스트와 2026-12-01 Codex 1회에서 이 지시가 뒤따른 Bash/CLI 호출 없이 답변되는 경로를 확인했다. 이전 220,859-token 실패 실행은 이 지시를 넣기 전이므로 비교 기준으로 쓰지 않는다. 설치 marketplace plugin에서 반복 검증하는 일은 남았다.
- `[x]` 해당 문구/패키징 검사: `./.venv/bin/python -m unittest tests.test_plugin_packages -v` 실행, 3개 통과. 모델 라우팅 선택이나 실제 절감 검증은 아니다.

### 완료 기준

- 깨끗한 테스트 계정/설정에서 문서명을 몰라도 첨부 질문의 첫 답이 근거를 갖고 나온다.
- 질문별 원본 보관본과 변환 결과가 실제 파일로 존재한다.
- Codex에서 훅 신뢰/승인이 필요하면 설치 안내가 정확하고 재현 가능하다. 필요한 승인을 숨기거나 신뢰 전 실행 성공으로 기록하지 않는다.
- 각 미지원/권한 오류 경로는 사용자가 다음에 할 일을 알 수 있는 실패 상태를 보여준다.

## 2. 사용자 행동에 따른 자동 처리

### 시나리오와 상태

| ID | 실제 행동 | 현재 자동화 근거 | 상태 |
|---|---|---|---|
| U1 | 파일 첨부 후 사실 질문 | OpenCode 첨부 처리 테스트, Codex 프로젝트 경로 훅 테스트 | `[~]` 실제 호스트 응답 미확인; Codex 훅에 첨부목록 필드가 없어 프롬프트에 경로가 없는 첨부는 훅만으로 자동 식별 불가 |
| U2 | 두 문서를 비교하고 공통점·차이점·예외 질문 | OpenCode 실제 견적 비교 통과. Codex 실제 비교 첫 응답의 계산 오류를 발견하고, 독립 합계·세금 포함/추가 구분·차액 검산 지침 적용 후 재검증 통과 | `[~]` Codex는 첫 응답에서 오류를 내고 재질문에서만 정정; 자동 첫 응답의 신뢰도와 반복 품질 미검증 |
| U3 | 파일명을 다시 말하지 않고 “그럼 부가세/예외는?” 후속 질문 | Codex 세션 archive 코드 및 OpenCode 동일 세션 실제 후속 질문 | `[~]` 실제 후속 답변은 정확했으나 호스트 문맥 토큰이 크고 미설치 대조군·반복 측정이 없어 절감 미판정 |
| U4 | 전체 요약 | Python의 섹션별 근거·예산 초과·`next` 테스트와 OpenCode 실제 bounded continuation | `[~]` 합성 문서 1회에서 주요 섹션·예외를 요약했으나 반복 품질 및 동일 조건 비용 미검증 |
| U5 | 조사 후 보고서/원본을 프로젝트에 저장하고 새 대화에서 검색 | 보고서 캡처·원본 인용·늦은 근거 업데이트 Python 테스트, OpenCode 실제 새 대화 archive 검색 | `[~]` 새 대화의 정답은 확인했으나 합성 보관본 1회, 출처 잡음·반복/대조 비용이 남음 |
| U6 | README/MD의 오타를 고치거나 기존 문서를 편집 | Codex/OpenCode 실제 Markdown 오타 수정에서 archive/search 도구 호출 0회 | `[~]` 두 호스트 합성 파일 수정은 정확했으나 각 1회; 기존 사용자 문서와 다른 편집 유형/반복은 미검증 |

### 해야 할 작업

- `[ ]` U1~U6를 각 호스트에서 실제 모델로 실행하고 시험 대화/결과를 보관한다.
- `[~]` U2 코드 테스트: Markdown 2개, 텍스트 PDF 2개, PDF+Markdown 조합을 분리해 보관·검색하고, Codex 직접 프롬프트에서 Markdown 2개 및 PDF+Markdown 경로를 함께 지정해 양쪽 규칙과 예외가 근거에 들어오는지 확인한다. 실제 모델 비교의 정확도와 최종 인용은 실제 호스트에서 추가 검증한다.
- `[~]` U3 Codex 코드 경로: `UserPromptSubmit.session_id`로 최근 읽기·비교 질문에서 직접 지정한 최대 4개 문서의 보관 버전을 최대 24시간 고정하고, “그럼 부가세/예외는?” 같은 후속 질문에 각 문서의 새 발췌를 전달한다. 세션 ID 원문은 저장하지 않고 해시 키를 사용한다. 실제 Codex 모델 대화에서의 답변 정확도와 비용은 미검증이다.
- `[~]` U4 코드 경로: whole-document 요약은 section-spanning evidence와 잘림 시 `next`에서 이어 읽도록 안내한다. OpenCode prompt/context 훅 테스트에서 bounded evidence의 `truncated`/`next`를 확인한 뒤 `tokensaver_docs_read`에 정확한 다음 줄을 넘긴다. 실제 모델이 모든 주요 섹션·예외를 빠짐없이 요약하는지는 미검증이다.
- `[~]` U5 코드 경로: OpenCode에서 조사 보고서와 원본 경로를 `tokensaver_docs_capture_research`에 넘기고, 새 세션에서 `tokensaver_docs_search_research`를 호출하는 테스트가 통과했다. Python 테스트는 exact quote/Markdown 줄 인용, 원본 링크, 늦게 도착한 근거 반영, 이미 고정된 citation 보존 및 사람의 수정본 보호를 확인한다. 실제 모델이 만든 조사 보고서의 품질과 새 대화 답변 정확도는 미측정이다.
- `[~]` U6 코드 경로: Codex 직접 훅과 OpenCode 파일 질문 라우터에서 영어 `fix/update/modify/change/add/append/insert/remove` 및 한국어 수정·개정·추가·삽입 표현을 읽기 증거 경로에서 제외하고 회귀 테스트를 통과했다. 실제 호스트에서 문서 보관·이미지 분석·reader 호출이 0회인지와 편집 결과가 정확한지는 미측정이다.

### 완료 기준

- U1~U6가 정확한 답·안전한 저장·요청에 맞는 도구 선택을 모두 충족한다.
- 각 시나리오는 Codex와 OpenCode 최소 3회 실행 결과를 기록한다. 미지원 호스트는 `미측정`으로 남기고 전체 통과로 표시하지 않는다.

### 2026-11-30 — U2 다중 파일·PDF 조합 및 U3 세션 재사용 확장

- Codex 직접 경로 훅은 한 번의 읽기·비교 질문에서 최대 4개 프로젝트 내부 파일 경로를 허용한다. 상대경로, 내부 절대경로, 한글 조사(예: `.md와`, `.pdf의`)를 처리하고 외부 경로는 차단한다.
- 복수 출처는 각 문서를 로컬 archive에 보관한 뒤 최대 500토큰의 공통 근거 예산으로 검색한다. 비교 질문에서는 모든 지정 출처에서 발췌가 하나 이상 반환되어야만 자동 근거를 전달한다. 한 출처라도 빠지면 불완전 비교를 보내지 않고 일반 도구 경로로 되돌린다. 원문 전체를 모델에 중복 전달하지 않는다.
- 동일 세션 매핑은 최대 4개 source/version/conversion 항목을 저장한다. 세션 ID는 해시로만 저장하고, 최대 24시간 후 만료된다. 후속 질문은 고정된 버전 집합을 대상으로 하며 다른 세션/무관한 프롬프트는 상속하지 않는다.
- U2 자동화 테스트: Markdown 2개, PDF 2개, PDF+Markdown 캡처/검색, Codex 직접 경로 Markdown 2개 및 PDF+Markdown 비교가 추가됐다. U3 단일 문서와 복수 문서 후속 질문, 재보관 방지·세션 격리 테스트도 추가됐다.
- U6 편집 의도 표현은 영어 `fix/correct/revise/replace/update/modify/change/polish/improve`, 한국어 `수정/편집/삭제/고쳐/바꿔/변경/다듬/업데이트/개정/추가해/넣어`까지 확장했다.
- U2 부분 근거 차단 가드까지 포함한 최신 커밋 `79df06bc24aeafa4a771bfc43c63642c6ba818a3`의 GitHub Actions 6개 조합이 모두 통과했다. [Actions](https://github.com/winter0123/tokensaver-docs/actions/runs/46346720643). 실제 Codex 모델 답변의 비교 정확도, 최종 인용, 문서 누락률, 토큰 비용은 별도 실험으로 남아 있다.

### 2026-11-30 — U1~U6 코드 경로 추가 검증

- U1: Codex 첫 질문에서 프로젝트 상대경로/절대경로를 인식하고, 프로젝트 밖 경로는 차단하며, 경로가 노출되지 않은 첨부는 추측하지 않는 테스트를 추가했다.
- U2: Markdown 2개, 텍스트 PDF 2개, PDF+Markdown 보관·검색 및 Codex 직접 Markdown 2개/PDF+Markdown 경로 비교 테스트가 통과했다. DOCX+Markdown 혼합 경로의 자동 근거 회귀 테스트는 통과했으나 실제 모델 비교 정확도는 미검증이다.
- U3: Codex `UserPromptSubmit.session_id`를 해시 키로 로컬 보관하고, 최근 직접 지정한 최대 4개 문서의 특정 archive version/conversion을 최대 24시간 고정해 “그럼 부가세/예외는?” 같은 후속 질문에 새 발췌를 전달한다. 동일 버전 재변환/재보관은 발생하지 않고, 무관한 질문·다른 세션·만료·안전하지 않은 경로·손상된 상태 파일을 거부하는 테스트가 통과했다.
- U4: 기존 전체 문서의 섹션별 예산·잘림 표시 테스트가 유지된다. 모든 섹션과 예외를 실제 모델이 빠짐없이 요약하는 품질 검수는 미실행이다.
- U5: 기존 조사 초안·원본 인용·새 대화 검색 및 늦게 도착한 근거 업데이트 테스트를 유지한다. 실제 모델이 만든 보고서와 새 Codex 대화의 종단 흐름은 미검증이다.
- U6: Codex 직접 경로 훅에서 영어 `fix/correct/revise/replace/update/modify/change/polish/improve/add/append/insert/remove`와 한국어 수정·편집·추가·삽입 표현을 읽기 질문과 구분해 편집 요청에는 문서 근거를 주입하지 않는 테스트를 추가했다.
- 검증: 커밋 `2df5fa7`의 GitHub Actions는 Ubuntu·macOS·Windows × Python 3.11·3.13 전 조합 통과. 전체 321개 테스트 중 50개는 빌드된 OpenCode 플러그인 등 환경 조건 때문에 skip, 나머지 271개 통과. https://github.com/winter0123/tokensaver-docs/actions/runs/46344159179
- 남은 부분: 실제 Codex/OpenCode 모델 응답 품질과 도구 선택, 새 대화 U5, 3회 반복 실사용은 미측정이다. Codex의 파일명·경로가 프롬프트에 없는 첨부는 현재 `UserPromptSubmit` 입력 스키마에 첨부목록 필드가 없어 이 훅 경로로 자동 발견할 수 없으며, 명시적 경로 또는 별도 문서 도구를 사용해야 한다.

## 3. 첫 원문이 모델에 전달되는 시점

### 현재까지 된 것

- `[x]` OpenCode 플러그인 소스의 prompt 훅 테스트에서 로컬 파일 본문이 일치할 때 긴 첨부가 제한 근거로 교체되고, 불일치할 때 원문 프롬프트가 보존되는 것을 확인한다.
- `[x]` 두 파일 모두 근거가 준비돼야 첨부 전체를 바꾸며, 준비되지 않은 파일이 하나라도 있으면 원문을 유지한다.
- `[~]` 소스 수준 prompt 훅 경계의 사용자 프롬프트 바이트/토큰은 동일 토크나이저로 비교한다. 실제 OpenCode 호스트 request trace와 호스트가 추가하는 시스템 문맥/토큰은 아직 관측하지 않았다.

### 남은 작업

- `[x]` OpenCode 플러그인 소스의 prompt 훅 경계에서 긴 합성 Markdown의 끝부분에 고유 표식(`UNIQUE_ORIGINAL_TAIL_…`)을 넣고, 첫 모델 입력으로 전달될 `prompt.text`에서 원문 블록과 표식이 제거되는지 확인한다.
- `[ ]` 같은 검사를 Codex CLI, Codex 데스크톱 및 실제 OpenCode 호스트 request trace에서도 관측한다.
- `[~]` 플러그인 경계에서 입력 전후의 토큰 수와 훅 동작은 기록한다. 테스트는 fake CLI와 테스트용 OpenCode SDK 어댑터를 사용하므로 실제 호스트 request trace나 시스템 문맥까지 측정한 값으로 해석하지 않는다.
- `[ ]` 실제 호스트 request trace를 저장하거나, 불가능하면 최종 모델 요청 경계까지 연결되는 관측 수단을 별도로 확보한다.
- `[~]` prompt 훅이 반환하는 사용자 메시지에서는 원문 첨부가 제거되고 제한된 evidence로 교체되는지 확인한다. 추가 시스템 문맥·도구 결과·호스트 내부 복사본의 중복 여부는 실제 호스트에서 미측정이다.
- `[ ]` 원문 전체 전송 경로와 변환 후 근거 경로의 첫 요청을 따로 판정한다. 첫 요청을 관측하지 못한 호스트는 미측정으로 남긴다.

### 완료 기준

- 모델에게 전달되기 전/후의 경계가 어떤 관측 수단으로 확인됐는지 기록돼 있다.
- 원문이 먼저 모델에 전달된 다음에만 요약 도구가 동작하는 경로는 자동 절감으로 판정하지 않는다.

### 2026-11-30 — OpenCode 첫 요청 사용자 프롬프트 경계 계측

- `tests/test_model_plugin.py::test_v2_first_prompt_replaces_long_inline_original_before_context`를 추가했다. OpenCode 플러그인 소스의 실제 `session.hook('prompt')` 함수에 긴 인라인 Markdown 첨부를 전달하고, 훅이 반환한 `prompt.text`를 모델에 넘길 사용자 입력으로 취급해 원문과 비교한다.
- 1,800개의 고유 tail 표식을 포함한 긴 합성 원문에서 고유 표식과 `<file>` 원문 블록이 제거되고 제한된 local evidence로 교체되는지 확인한다. 원문·교체 프롬프트 토큰 수는 같은 `cl100k_base` tokenizer로 계산하며, 교체 후 입력이 원문 입력의 1/8 미만인지 검사한다.
- 최신 커밋 `01df3848f12380eb5b04186a7814f71bd818d4fd`의 GitHub Actions: Ubuntu·macOS·Windows × Python 3.11·3.13 6개 조합 모두 통과. 328 tests, 11 environment skips. [Actions](https://github.com/winter0123/tokensaver-docs/actions/runs/46346038994)
- 한계: 이 테스트는 플러그인 소스의 prompt 훅과 fake CLI/test SDK adapter를 사용한다. 실제 OpenCode 호스트의 최종 네트워크 request, 추가 system prompt, tool 결과 및 청구 토큰을 관측한 것은 아니다. Codex CLI/데스크톱의 첫 요청 경계도 미측정이다.

## 4. 원본은 한 번 보관하고 질문별로 필요한 양만 전달

### 현재까지 된 것

- `[x]` 프로젝트 archive는 원본 버전·변환 Markdown·연결 자산을 보관하고 기존 archive 재사용/변경 버전 처리 테스트를 포함한다.
- `[x]` 관련 테스트: `tests/test_knowledge.py::test_document_question_archives_source_for_later_sessions`, `test_linked_image_changes_version_and_corruption_blocks_evidence`.
- `[x]` 문서 context는 예산 제한, 줄 근거, 다음 구간, 긴 단일 줄 절단, 예외 인접 구간 처리를 테스트한다.
- `[x]` OpenCode 복수 Markdown 근거 예산은 문서 수에 따라 나눠 적용하고, 모든 근거가 준비된 뒤에만 첨부를 교체한다.
- `[x]` OpenCode 같은 세션 후속 질문은 파일 원문을 다시 전달하지 않고, 저장된 문서 경로를 `tokensaver_docs_context` 검색 도구 안내에 연결한다. 다른 세션과 무관한 질문에는 연결을 해제한다.
- `[~]` 원본이 한 번만 변환되는지는 일부 캐시 테스트가 있지만, 실제 호스트 10회 대화에서 archive·분석·근거 재주입의 횟수와 토큰을 함께 세지 않았다.

### 남은 작업: 반복 대화 비용 분해

- `[~]` OpenCode 소스 훅 테스트에서 후속 질문은 `prepare` 재호출 없이 `context` 검색을 호출한다. 같은 문서 질문의 재검색 호출 수와 실제 모델 답변 품질·토큰 비용은 실제 호스트에서 계측해야 한다.
- `[~]` OpenCode 소스 훅 테스트에서는 첫 질문에서 원문 첨부가 bounded evidence로 한 번 교체되고, 같은 세션 후속 질문에는 원문/이전 발췌를 다시 첨부하지 않고 기존 source를 검색하도록 연결한다. 다른 세션·무관한 질문은 source 연결을 상속하지 않는다. 실제 호스트 request trace와 3회 반복 비용은 미측정이다.
- `[~]` OpenCode U5 경로는 새 session ID에서 `tokensaver_docs_search_research`로 기존 archive를 검색하는 코드와 `test_v2_research_capture_and_fresh_chat_search_use_archive_tools`가 있다. 실제 OpenCode 호스트에서 새 대화 답변은 정확했으나, 첫 시도에서 구체적이지 않은 검색어·없는 tool 이름·반복 원문 읽기가 발생해 해당 동작을 플러그인 지침과 실행 훅으로 제한했다. 보관 원본 재변환 0회는 확인했지만 최종 request 비용의 대조군·반복 측정은 미검증이다.
- `[~]` Codex 동일 세션은 원본 파일 이동 후에도 이전 archive version을 참조하는 경로와 `test_same_session_follow_up_uses_archive_after_original_is_moved`가 있다. 실제 Codex 호스트에서 출처 경로·인용 표시가 유지되는지는 미검증이다.
- `[~]` 짧은 합성 Markdown에서 실제 `serialize_context` 결과의 크기와 동일 질문·지시문을 둔 전문/evidence 비교 envelope 추정치를 나눠 측정하는 오프라인 benchmark `benchmarks/short_document_context_demo.py`를 추가했다. 결과와 한계는 2026-12-01 진행 로그에 기록한다. 실제 호스트 안내·대화 이력·모델 사용량은 미측정이다.
- `[ ]` 긴 문서와 이미지 포함 문서는 생성된 파일 크기뿐 아니라 모델에게 실제 전달된 input/output/cache/reasoning 토큰을 질문별로 기록한다.

### 완료 기준

- 같은 증거 재질문에서 불필요한 원본 재변환·이미지 분석이 0회다.
- 같은 대화에서 이전 질문과 같은 근거를 재전송하는지 여부를 로그로 확인한다. 재전송된다면 줄이거나, 누적 절감에 불리하면 그 비용을 합산한다.
- 새 쟁점의 근거는 정확히 필요한 범위만 추가한다. 새 대화에는 답할 근거 자체가 제공된다.
- 원본/이미지 변경 전후 인용이 섞이지 않는다.

### 2026-11-30 — U4 전체 요약의 잘림·이어 읽기 경계 검증

- `tests/test_context.py`의 broad summary 회귀 테스트는 섹션별 evidence, 예산 초과 시 `truncated`/`next`, 예외 인접 문맥을 확인한다. OpenCode 플러그인 통합 테스트 `test_v2_whole_document_summary_continues_from_bounded_next_line`도 추가했다.
- 새 테스트는 전체 문서 요약 질문에 대해 section-spanning/continuation 지침이 붙고, context 도구가 20행까지의 근거와 `next.start_line=21`을 반환하며, 이어지는 bounded read에 정확한 21행이 전달되는지 확인한다. 추가 원문 전체 전송이나 reader 호출은 사용하지 않는다.
- 검증: 커밋 `ed40f41df7b36971a384272a4fd8ce8fa4d64f56`의 Actions 6개 조합 통과. Ubuntu Python 3.13 로그 기준 332 tests, 11 environment skips. [Actions](https://github.com/winter0123/tokensaver-docs/actions/runs/46347570656)
- 한계: 테스트는 fake CLI·테스트 SDK 어댑터에 의한 도구 경로 확인이다. 실제 모델이 문서의 앞·중간·끝 규칙과 예외를 모두 포괄하는 요약을 작성하는지, 다음 구간을 계속 읽고 답을 수정하는지는 실제 호스트 대화에서 미측정이다.

### 2026-11-30 — U5 OpenCode 보고서 보관 및 새 대화 검색 경로 검증

- `tests/test_model_plugin.py::test_v2_research_capture_and_fresh_chat_search_use_archive_tools`를 추가했다. 조사·보고서 저장 요청의 세션 안내가 `tokensaver_docs_capture_research`를 선택하는지, 보고서와 원본의 프로젝트 상대경로를 실제 tool wrapper가 `knowledge capture PROJECT -- REPORT SOURCE`로 전달하는지 확인한다.
- 새 `sessionID`의 저장 연구 후속 질문은 `tokensaver_docs_search_research` 안내를 받으며, `knowledge search PROJECT QUERY --max-tokens 500` 호출로 이어지는지 검사한다. 같은 대화 상태를 새 대화에 상속하지 않고 프로젝트 archive를 통해서만 검색한다.
- 기존 Python 테스트 `test_hook_archives_and_searches_without_model_calls`는 report JSON과 원본 파일의 archive, Markdown 줄 인용 및 [원본] 링크, 변경 원본 감지, 사람의 수정본 보호를 확인한다. `test_late_evidence_updates_report_and_keeps_pinned_citation`은 누락된 원본이 뒤늦게 저장됐을 때 새 citation을 추가하면서 이미 고정된 citation을 유지하는지 확인한다.
- 검증: 커밋 `a6c31d0675ff06e6e94d7ef71d38a7ac1943f12b`의 GitHub Actions 6개 조합 통과. Ubuntu Python 3.13 로그 기준 331 tests, 11 environment skips. [Actions](https://github.com/winter0123/tokensaver-docs/actions/runs/46347166008)
- 한계: 테스트는 fake CLI와 테스트용 OpenCode SDK 어댑터를 사용하며 실제 모델이 보고서를 작성한 결과·출처의 사실성·새 대화 답변 품질·실제 호스트 토큰 비용은 검증하지 않는다.

### 2026-11-30 — U2 부분 근거 차단 및 OpenCode U3 반복 질의 경계 검증

- Codex 직접 경로의 다중 문서 비교는 최대 4개 출처 모두에서 근거 발췌가 반환된 경우에만 자동 전달한다. 500토큰 예산/키워드 검색 때문에 한 출처가 누락되면 완결된 비교 근거처럼 주입하지 않고 빈 결과를 반환한다.
- 회귀 테스트 `test_codex_multi_document_prompt_does_not_send_partial_comparison`를 추가했다. 두 파일을 지정했지만 질문과 매칭되는 근거가 한 문서에만 있을 때 자동 비교 결과가 반환되지 않는지 검사한다.
- OpenCode의 `test_v2_same_session_follow_up_reuses_source_without_replaying_original`은 첫 inline 첨부에서 원문을 bounded evidence로 교체한 뒤, 같은 세션 후속 질문을 이전 source에 연결하고 `tokensaver_docs_context`만 호출하는지 검사한다. `prepare` 재호출은 없고 다른 세션/무관한 질문은 기존 source를 상속하지 않는다.
- 검증: Codex 부분 근거 차단 최신 커밋 `79df06bc24aeafa4a771bfc43c63642c6ba818a3`의 6개 matrix 통과. OpenCode 반복 질의는 커밋 `fe610d12ffcff58f216218ecee7f631c4d3f89b8`의 6개 matrix 통과. [Codex 비교 Actions](https://github.com/winter0123/tokensaver-docs/actions/runs/46346720643) · [OpenCode 후속 Actions](https://github.com/winter0123/tokensaver-docs/actions/runs/46346465060)
- 한계: 두 테스트 모두 플러그인/훅 경계의 코드 검증이다. 실제 모델이 두 문서 모두를 정확히 비교하는지, 후속 답변이 맞는지, 호스트 최종 request와 누적 토큰이 실제로 줄어드는지는 미측정이다.

## 5. 모델과 이미지 선택은 필요한 순간에만

### 현재까지 된 것

- `[x]` 일반 문서 질문은 기본적으로 로컬 evidence 경로를 사용하고 별도 reader 모델은 명시 설정/요청 시 사용할 수 있다.
- `[x]` OpenCode source-hook 테스트에서 일반 문서 질문이 `tokensaver_docs_context`만 호출하고 `reader`, `setup-model`, `--reader-runtime`, `--reader-model`을 호출/전달하지 않는지 확인한다. 실제 Codex·OpenCode 사용자 설정과 청구 토큰은 미측정이다.
- `[x]` OpenCode 모델 선택 폼, 선택한 모델, 외부 전송 동의, 이번 요청만 허용/기본값 설정을 다루는 테스트가 있다.
- `[x]` 이미지 호환 모델이 없을 때 `model_incompatible` 상태를 거쳐 모델 선택 또는 `save-path`로 처리하는 코드·테스트가 있다.
- `[x]` `save-path`는 이미지 파일을 보존하고 Markdown에 `[이미지]` 및 상대 경로를 기록한다. 저장 옵션 재사용 테스트가 있다.
- `[~]` 별도 reader 호출은 설정에 따라 여러 발췌의 선택 작업을 수행한다. 이제 `reader_payload_measurement`가 Codex/Claude의 명시 요청·응답 본문과 OpenCode의 첨부 본문·로컬 agent 안내·CLI 지시를 `cl100k_base`로 추정하고, runtime/model·문자 수·범위를 결과에 기록한다. 숨겨진 호스트 시스템 문맥, cache, reasoning, 재시도, 공급자 청구량은 포함하지 않으며 reader+주 모델 전체 토큰 절감은 여전히 실제 호스트에서 미측정이다.

### 남은 작업

- `[~]` OpenCode 일반 문서 질의는 기본 local context 경로만 선택하는 source-hook 테스트가 있다. 실제 새 사용자/기본 설정에서 일반 PDF·Markdown 질의의 모델 선택 UI·원격 모델 호출이 0회인지 Codex/OpenCode 양 호스트에서 확인해야 한다.
- `[~]` OpenCode 코드 경로는 `model_incompatible` 응답 뒤 `모델 바꾸기` 또는 `save-path`를 native question UI로 표시하고, 완료된 선택을 같은 변환 요청에 이어 적용한다. 관련 UI answer/state 처리 테스트가 있다. 실제 OpenCode 호스트에서 UI 표시·다음 요청 적용·실패 시 재질문 여부는 미검증이다.
- `[~]` 코드 회귀 테스트: 같은 이미지의 반복 검색은 image provider를 재호출하지 않고, 연결 이미지의 바이트가 바뀌면 과거 설명을 evidence로 재사용하지 않으며 다음 명시적 `prepare` 요청에서 새 해시의 이미지를 한 번 재분석한다. 실제 호스트 UI에서 반복 질문/재분석 횟수를 관측하는 검증은 남아 있다.
- `[ ]` 별도 reader를 쓰지 않는 로컬 검색 기준군과 reader 사용군을 같은 문서·질문·호스트에서 비교한다. 비용은 `reader input + reader output + main model input + main model output + reasoning + cache`로 보고한다.
- `[ ]` reader가 필수 예외/조건을 골라내는 정답률도 검수한다. 토큰 감소가 오류 증가와 맞바뀌면 통과시키지 않는다.
- `[~]` `model_setup.select_model`은 일회성 선택을 저장하지 않고, 기본값 저장은 별도 확인을 요구한다. OpenCode UI는 `이번에만 허용`과 지속 동의를 구분하며 `workflow_preferences`에 영구 설정을 저장하는 코드·회귀 테스트가 있다. 실제 호스트의 자연어 지시가 정확히 일회성/영구 동작으로 이어지는지는 미검증이다.

### 완료 기준

- 일반 문서 읽기에 모델 선택이 필요하지 않다.
- 이미지 외부 전송은 선택된 목적지와 사용자 승인 없이 실행되지 않는다.
- 모델 미지원 시 사용자에게 가능한 선택이 보이고, 한 번 고른 선택이 요청 범위에 맞게 적용된다.
- reader는 전체 입력/출력 합계와 품질 기준을 동시에 통과한 작업에만 기본 추천한다.

### 2026-11-30 — 이미지 설명 캐시와 변경 해시 재분석 경계

- `tests/test_context.py::test_search_reuses_selected_image_description_without_new_requests`는 이미지를 한 번 분석해 보관한 뒤 문서 검색을 실행해도 이미지 provider가 재호출되지 않는지 확인한다.
- `test_changed_linked_image_cannot_reuse_old_description_as_current`를 확장했다. 연결 이미지가 red→blue로 바뀌면 검색 단계에서 이전 `red triangle` 설명을 근거로 반환하지 않고 상태를 partial로 표시하며, 후속 명시 `prepare_documents(..., transcribe_images=True)` 실행 시 새 이미지 설명 `blue circle`을 생성한다. provider 호출 횟수는 초기 1회에서 변경 후 2회로 증가한다.
- 검증: 커밋 `ae57961247e8f5d5585c6ae15dcbeedba1cf7172`의 Actions 6개 조합 통과. Ubuntu Python 3.13 기준 336 tests, 11 environment skips. [Actions](https://github.com/winter0123/tokensaver-docs/actions/runs/46349835658)
- 한계: 이는 preparation/context 경계의 provider mock 테스트다. 실제 새 세션에서 이미지 변경을 감지하고 호스트가 중복 모델 호출 없이 정확히 한 번 처리하는지, 실제 모델 설명 정확도는 사용자 호스트에서 미측정이다.

### 2026-11-30 — Reader 명시 payload 사용량 추정 추가

- `tokensaver_docs/reader.py::payload_measurement`를 추가해 Reader에 실제로 전달한 텍스트와 반환 텍스트를 `cl100k_base`로 계수하고 `reader_payload_measurement`에 입력/출력/합계 추정치, runtime/model, 문자 수, 계측 범위를 기록한다.
- Codex와 Claude는 명시 request body와 응답 본문을 센다. OpenCode는 첨부 파일 내용, 임시 `tokensaver-reader` agent instruction, CLI prompt를 합친 명시 payload를 센다.
- `tests/test_reader.py`는 Claude 입력·응답 추정, OpenCode 첨부+agent+CLI 요청 추정, 기본 local 경로에서 subprocess와 usage metadata가 생기지 않는 경우를 검증한다.
- 검증: 커밋 `b2fde8f32bce72bcf6ba2b3177f84f9b37e8e675`의 GitHub Actions 6개 조합 통과. Ubuntu Python 3.13 기준 336 tests, 11 environment skips. [Actions](https://github.com/winter0123/tokensaver-docs/actions/runs/46349344888)
- 한계: 이 값은 명시 payload 문자열 추정치이지 공급자 API 청구량이 아니다. 호스트가 추가하는 system/developer instructions, cache hit, reasoning tokens, 재시도, 실제 reader 비용과 주 모델 요청의 비용을 합친 절감 효과는 포함하지 않는다. Reader를 사용/미사용한 동일 문서·질문 대조 실험도 별도 필요하다.

### 2026-11-30 — U6 편집 의도 라우팅 및 기본 Reader 경로 확인

- Codex 직접 경로 훅과 OpenCode `documentQuestionSources()`의 편집 의도 판별에 영어 `fix/correct/revise/replace/update/modify/change/polish/improve/add/append/insert/extend/remove`와 한국어 수정·편집·삭제·바꾸기·업데이트·개정·추가·덧붙임·삽입 표현을 추가했다. 물음표가 있는 문장형 편집 요청도 읽기 질문으로 처리하지 않는다.
- OpenCode 회귀 테스트는 `README.md`를 고치거나 새 섹션/문장을 추가하는 영어·한국어 표현을 포함하고, 이러한 요청에는 문서 근거 지침을 주입하지 않도록 확인한다.
- U6 Code/Docs 테스트 커밋 `9c7858b4fd061f50795d874db950220820741ccd`의 GitHub Actions 6개 조합이 모두 통과했다. [Actions](https://github.com/winter0123/tokensaver-docs/actions/runs/46347938594)
- 5절 추가 테스트 `test_v2_ordinary_document_question_uses_local_context_without_reader_setup`는 일반 문서 질문이 OpenCode에서 로컬 `tokensaver_docs_context`만 호출하고 Reader/모델 설정/원격 reader 옵션을 추가하지 않는 경계를 검사한다. 이 커밋의 전체 6개 조합 실행은 현재 진행 중이며 결과 확인 뒤 상태를 갱신한다.
- 한계: 실제 Codex/OpenCode 편집 요청에서 파일 변경이 일어나는지, 이미지 분석·Reader·원격 호출이 0회인지, 일반 문서 응답 품질과 최종 토큰 비용은 실제 사용자 호스트에서 미측정이다.

### 2026-11-30 — U6 양 호스트 편집 라우팅 및 5절 로컬 Reader 기본 경로

- Codex `UserPromptSubmit`와 OpenCode `documentQuestionSources()`가 문서 읽기 질문과 편집 요청을 구분한다. OpenCode는 편집 의도 목록에 `fix/correct/revise/replace/update/modify/change/polish/improve/add/append/insert/extend/remove` 및 한국어 수정·개정·추가·덧붙임·삽입 표현을 반영했다.
- `test_v2_document_questions_prefer_search_for_the_named_source`에 영어·한국어의 물음표가 포함된 편집 문구를 추가했고, 해당 요청은 문서 context guidance를 반환하지 않는지 확인한다. Actions run `46347938594`가 6개 OS/Python 조합 모두 통과했다.
- `test_v2_ordinary_document_question_uses_local_context_without_reader_setup`는 일반 문서 질문이 OpenCode에서 로컬 `tokensaver_docs_context`만 호출하고 Reader/model setup/`--reader-runtime`/`--reader-model`을 호출하지 않는지 검증한다. Actions run `46348123824` 6개 조합 통과; Ubuntu Python 3.13 기준 333 tests, 11 environment skips.
- 한계: 실제 호스트에서 편집이 정확히 수행되는지, 별도 Reader/이미지 분석/원격 호출이 실제로 0회인지, 응답 품질과 최종 청구 토큰은 아직 미측정이다.

## 6. Codex 후속 턴 6,000토큰 차이 원인 분리

이 항목은 다른 최적화보다 먼저 진행한다. 이유는 첫 질문 절감만 보고 최적화가 성공했다고 결론 내리면 후속 턴의 고정 비용을 놓치기 때문이다.

### 현재 상태

- `[x]` 사용자 질문별 분석에서 첫 턴 34,095 절약, 두 번째 질문 6,044 추가, 7회 누적 역전, 10회 누적 21,175 추가라는 관찰이 제기됐다.
- `[x]` 연결군에 674자 문서 evidence가 한 번, 22,550자 호스트 스킬/환경 문맥이 기록됐다는 단서가 공유됐다.
- `[~]` `scripts/analyze_codex_rollout.py`와 전용 테스트 15개를 보강했다. 응답별 `last_token_usage` 우선, 누적 snapshot 중복 감지/구형 로그 차분, 필드 누락·호스트 실패·중도 종료·중복/누락 session ID 제외, session ID 해시화, 조건별 최소 3개 독립 세션 게이트, 사용자·Assistant 대화 문자 수 및 TokenSaver evidence/skill/instruction 문자 수를 집계한다. GitHub Actions 6개 OS/Python 조합에서 통과했다([run 46355368475](https://github.com/winter0123/tokensaver-docs/actions/runs/46355368475), [run 46355514685](https://github.com/winter0123/tokensaver-docs/actions/runs/46355514685)). 실제 사용자 rollout 원본은 아직 확보·분석하지 않았다.
- `[~]` 원본 JSONL에서 저장된 메시지·지시문·TokenSaver 표식의 문자 수, 도구 수, 모델/CLI 버전, 턴별 토큰 합계는 분리한다. 집계 토큰을 호스트 안내·다른 플러그인·TokenSaver skill/evidence·대화 이력에 정확히 배분할 수는 없다. 실제 로그가 확보되면 관측된 범위와 미확인 항목을 구분해 해석해야 한다.

### 롤아웃 로그 분석기 사용법

분석기는 로컬 Codex CLI 세션 로그를 읽고 프롬프트·응답 본문, 작업 디렉터리, 도구 인수를 결과 JSON에 복사하지 않는다. `last_token_usage`가 있으면 응답별 사용량으로 우선 사용한다. `total_token_usage`는 같은 누적 스냅샷의 중복 여부를 확인하고, `last_token_usage`가 없는 구형 로그에서만 이전 누적값과의 차분을 보조적으로 사용한다. 누적 카운터가 감소해도 `last_token_usage`가 있으면 해당 응답 사용량은 유지하고 이상 징후를 별도 기록한다.

    python scripts/analyze_codex_rollout.py \
      --condition A \
      --process-exit-code 0 \
      --output /tmp/codex-condition-A.json \
      /path/to/rollout-run-1.jsonl \
      /path/to/rollout-run-2.jsonl \
      /path/to/rollout-run-3.jsonl

- 조건별로 최소 3개의 서로 다른 새 대화 로그를 넣고 A, B, C, D는 각각 별도 실행한다. 모든 파일은 해당 Codex 프로세스가 정상 종료 코드 0으로 끝난 실행이어야 한다. 실패·중단·rate limit 후 이어간 세션은 정상 실행과 분리한다.
- macOS/Linux 기본 로그 위치는 보통 ~/.codex/sessions/ 아래다. 실행별 로그 파일을 구분하고 원본 JSONL은 저장소에 커밋하지 않는다. 압축된 .zst 파일은 먼저 압축 해제한 뒤 분석한다.
- input_tokens에 캐시 입력이 포함되므로 cached_input_tokens를 총 입력에 다시 더하지 않는다. 캐시 수치는 입력 토큰의 하위 분류다.
- 분석 결과의 prompt_attribution은 로그에 남은 메시지/지시문/TokenSaver 표식의 문자 수만 기록한다. Codex rollout의 집계 토큰만으로 호스트 안내, 다른 플러그인, TokenSaver 설명, evidence, 대화 이력을 각각 정확한 토큰 수로 나눌 수 없다. 누락된 구성요소는 0이 아니라 알 수 없음이다.
- --process-exit-code 0은 실제 호스트 프로세스 종료 코드를 기록한 경우에만 사용한다. Codex 데스크톱처럼 종료 코드를 확보하지 못한 실행은 미측정으로 남긴다.

### A~D 요약 리포트 비교기

분석기에서 조건별 JSON을 만든 뒤 비교기를 실행한다.

    python scripts/compare_codex_conditions.py \
      --a /tmp/codex-condition-A.json \
      --b /tmp/codex-condition-B.json \
      --c /tmp/codex-condition-C.json \
      --d /tmp/codex-condition-D.json \
      --turns 10 \
      --output /tmp/codex-condition-comparison.json

- 조건당 최소 3개 독립 세션, 정상 종료, 세션별 10턴, 동일 모델·Codex CLI 버전이 아니면 비교를 거부한다. 세션 ID는 해시 키로 중복을 확인하고 비교 결과에는 세션 키나 원본 로그 내용을 복사하지 않는다.
- \`B_minus_A\`는 플러그인 설치만의 중앙값 차이, \`C_minus_B\`는 문서 자동 처리 추가 비용, \`C_minus_D\`는 TokenSaver 훅/evidence ON 대 OFF의 차이다. 음수는 왼쪽 조건이 토큰을 덜 사용했음을 의미한다.
- 전체 중앙값과 각 턴 중앙값의 차이를 함께 출력한다. effort, system prompt, 캐시 상태, 권한, 다른 skills/plugins/MCP가 동일한지는 사용자가 실험 기록과 함께 수동 확인해야 한다. 비교기의 차이는 중앙값 차이지 구성요소별 정확한 인과 토큰 분배가 아니다.

분석기는 계측 보조 도구일 뿐, Codex 실제 실행·질문 품질 검수·설치 상태 비교를 대신하지 않는다. 따라서 A~D 대조 실험과 원인 판정은 완료 처리하지 않는다.

### 실험 설계

- `[ ]` 조건 A: 플러그인 미설치. 동일 모델/버전/계정에서 문서 없는 짧은 대화 10턴.
- `[ ]` 조건 B: 플러그인 설치만, 문서 기능 미사용. A와 같은 비문서 대화 10턴.
- `[ ]` 조건 C: 플러그인 설치 + 자연어 문서 자동 처리, 같은 문서 질문 10턴.
- `[ ]` 조건 D: 동일 문서 질의에서 TokenSaver 훅/evidence만 비활성화한 대조 실행. 가능한 경우 나머지 플러그인/스킬 목록은 C와 동일하게 고정한다.
- `[ ]` 조건 E: 같은 문서·질문·권한에서 별도 reader 설정을 켠 실행. 이 조건은 기본 Codex 비용 분리가 끝난 뒤 수행한다.
- `[ ]` 모든 조건은 새 대화, 같은 모델/effort, 같은 시스템 설정, 같은 캐시 상태, 같은 프로젝트/문서를 사용한다. 스킬/플러그인 목록과 버전, MCP 서버, 훅 신뢰 상태, 권한을 스냅샷으로 남긴다.
- `[ ]` 각 실행을 최소 3회 반복하고 가능하면 실행 순서를 교차한다. 하나의 계정 제한 오류 후 이어간 세션은 새 실행과 구분한다.
- `[ ]` 매 턴별 input/output/reasoning/cache 토큰, 누적값, 사용자 메시지 길이, 도구/훅 호출, 문서 원문/근거 주입 횟수를 표로 저장한다.
- `[ ]` 추가 문맥은 원문 크기와 토큰 수를 다음 바구니로 분리한다: 호스트 기본 안내, 기타 플러그인/스킬 설명, TokenSaver skill/tool 설명, TokenSaver evidence, 이전 대화 이력, 모델 답변/추론.
- `[ ]` 차이가 TokenSaver 소유 문맥에서 나오면 실제 사용에 필요한 순간에만 설명을 추가하도록 줄인다. 호스트 외부 비용은 TokenSaver 코드 탓으로 단정하지 않고도, 배포 시 사용자에게 보이는 추가 총비용은 별도로 기록한다.

### 완료 기준

- 2~10턴 비용 차이에 대해 질문별 증거가 있고, 호스트 문맥/플러그인/이력/근거 비용이 분리돼 있다.
- 전체 대화 총토큰의 중앙값과 범위를 미연결/설치만/자동 처리 조건으로 비교한다.
- TokenSaver 연결로 추가된 비용이 있으면 원인과 상쇄되는 절감이 어디서 발생하는지 설명 가능하다. 설명되지 않은 누적 역전은 실패/미측정이며 절감 성공으로 분류하지 않는다.

### 2026-11-30 — Codex A~D 독립 세션 및 비교 보고 게이트 보강

- \`scripts/analyze_codex_rollout.py\`는 session ID를 SHA-256 해시 키로만 출력하고, ID가 빠진 로그·동일 ID 중복·종료되지 않은 lifecycle 작업·누락된 필수 usage field·비정상 종료를 실험 표본에서 제외한다. 각 condition CLI는 서로 다른 정상 세션 3개가 있어야 exit 0을 반환한다.
- 이전 사용자/Assistant 메시지 본문은 원문을 내보내지 않고 각각의 문자 수만 집계한다. 사용자 질문, Assistant 대화 이력, TokenSaver evidence, skill, persisted instructions, 도구 호출 수를 구분하지만 정확한 component token attribution으로 해석하지 않는다.
- \`scripts/compare_codex_conditions.py\`를 추가했다. A/B/C/D의 redacted JSON을 받아 condition medians, \`B-A\`, \`C-B\`, \`C-D\`, 10개 턴별 token delta를 출력한다. 최소 3개 독립 session, 10턴, 동일 모델·CLI 버전 조건이 충족되지 않으면 거부한다.
- 테스트: \`tests/test_codex_rollout.py\` 15개와 \`tests/test_compare_codex_conditions.py\` 6개를 추가/확장. 최신 comparator 커밋 \`84a4079386a35f80701059077dc4efd4f59cb9be\`의 Actions 6개 조합 통과; Ubuntu Python 3.13 기준 전체 347 tests, 11 environment skips. [Actions](https://github.com/winter0123/tokensaver-docs/actions/runs/46355759225)
- 한계: 실제 \`~/.codex/sessions/*.jsonl\` 원본은 이 작업에서 읽을 수 없어 A~D의 수치 비교는 아직 실행하지 못했다. effort/cache/system/기타 plugins·skills/MCP 상태는 실험 기록에서 별도로 맞춰야 한다.

## 7. 실제 사용량 시험과 출시 순서

실행 우선순위와 완료 기준은 앞의 **「남은 작업 실행 순서」** 표 하나를 기준으로 한다. 이 절은 실행자를 위한 측정 절차와 이미 확인된 배포 검증을 정리하며, 과거의 단계 표를 별도 진행표로 중복 관리하지 않는다.

### 1단계 — Codex 비용 원인 분리

- A~D의 조건, 분석 명령, JSON 출력 한계는 6절을 따른다. 분석기와 비교기는 구현·테스트됐지만 실제 A~D 3회 반복은 미실행이다.
- A/C 10턴 기존 파일럿은 조건당 1회, citation 실패, 매우 큰 input 사용량으로 최종 비교 자료가 아니다. 같은 규모의 반복을 비용 검토 없이 실행하지 않는다.
- 먼저 사용자 제공 rollout JSONL이 있는지 확인한다. 없으면 새 실험의 모델/권한/버전과 예상 사용량을 정한 다음, 저비용 유효 pilot부터 실행한다. 모든 원시 JSONL은 로컬에만 둔다.

### 2단계 — OpenCode 고정 비용 및 실제 플러그인 smoke

- Orca/OpenCode에서 업데이트된 plugin-only 패키지가 로드됐는지 확인한다. native plugin tool 등록, 내부 MCP discovery/중복 등록 부재, 일반 `hi` 정상 응답을 확인하고 로그를 남긴다.
- 이어 같은 모델/provider/OpenCode 버전으로 plugin off/on 비문서 `hi`를 짝지어 최소 3회 실행한다. 응답시간과 input/cache/output usage를 기록하고 cache input을 총 input에 중복 합산하지 않는다.

### 3단계 — OpenCode 문서 대화 비용

- 같은 파일·질문·모델·provider·plugin 설정으로 A/C를 비교한다. 첫 문서 질문, 같은 문서 후속, 새 쟁점, 새 대화 검색을 포함해 1·3·10턴 누적을 기록한다.
- 조건별 독립 세션을 최소 3회 실행하고 정확도·예외·citation을 통과한 run만 비용 성공 표본으로 계산한다. 조건당 한 번뿐인 과거 3턴 13.2% 추가 결과는 실패 경고/기준점으로 보존하되 최신 성과로 취급하지 않는다.

### 4단계 — U1~U6 실제 호스트

- U1 첨부 사실 질문 → U2 문서 비교 → U3 파일명 없는 같은 세션 후속 → U4 전체 요약/예외 → U5 조사 저장 후 새 대화 재검색 → U6 기존 파일 편집 순으로 실행한다.
- 각 호스트에서 시나리오별 최소 3회 실행한다. 답·출처·예외·archive/Markdown/image 생성·재변환 및 도구 호출·수동 개입을 기록한다. 첨부 경로가 호스트 API에 제공되지 않으면 자동 발견 성공으로 간주하지 않는다.

### Codex 실제 호스트 smoke test — 사용자 PC에서 수행

- `[ ]` 최신 `tokensaver-docs-feature-release-preview` 아티팩트에서 본인 Mac CPU에 맞는 통합 ZIP을 내려받고 압축을 푼다. macOS 설치 스크립트 `sh install.command`를 실행하고 Codex를 선택한다(선택 번호 2). Codex CLI가 설치돼 있지 않으면 먼저 Codex CLI를 설치한다.
- `[ ]` 설치 직후 터미널에서 `codex --version`, `codex plugin marketplace list`, `codex plugin list --json`을 실행해 CLI 버전·등록된 marketplace·TokenSaver의 installed/enabled 상태를 기록한다.
- `[ ]` Codex를 재시작하고 프로젝트를 연다. `/plugins`에서 TokenSaver Docs가 enabled인지 확인한다. 비활성 상태면 선택 후 Space로 활성화한다. `/hooks`에서 플러그인 번들의 `UserPromptSubmit` 훅을 검토·신뢰한다.
- `[ ]` 새 대화에서 아래 명시 경로 질문을 실행한다: `docs/advanced-usage.ko.md에서 UserPromptSubmit 입력에 파일 첨부 경로가 없을 때의 제한과 우회 방법을 요약해줘.` 답변에 “명시적 프로젝트 상대경로 또는 TokenSaver 문서 도구”가 포함되는지, 관련 출처 문맥이 누락되지 않는지 확인한다.
- `[ ]` 같은 대화의 후속 질문 `그럼 다음 문서 질문에서는 파일 경로를 어떻게 지정해야 해?`를 실행해 세션 문서 연결이 유지되는지 확인한다. 새 대화를 열면 세션 연결을 상속하지 않는 점도 별도 확인한다.
- `[ ]` 기록할 항목: OS/CPU, Codex CLI 버전, plugin list의 TokenSaver 항목, `/plugins` enabled 상태, `/hooks` trust 상태, 첫 질문과 후속 질문의 답변 정확도, 실패/수동 개입 여부. API key·토큰·개인 경로는 결과 공유 전에 제거한다.
- 이 테스트는 명시 경로가 포함된 Codex 훅 흐름만 검증한다. 경로가 없는 첨부의 자동 발견은 현재 `UserPromptSubmit` 스키마에서 지원하지 않으므로 이 테스트의 통과 기준에 포함하지 않는다.

### 5단계 — Reader·이미지·추가 호스트

- Reader on/off를 같은 입력과 질문으로 비교해 Reader와 주 모델의 합산 비용 및 품질을 기록한다. 코드의 `cl100k_base` 명시 payload 추정값은 실제 청구량으로 간주하지 않는다.
- 비전 미지원 모델의 실제 UI에서 **모델 변경** 또는 **이미지 파일 저장 후 `[이미지]`와 경로만 표시**를 선택할 수 있는지 확인한다. 선택한 변경 모델의 답 품질, 원본 asset, Markdown 경로, 재분석 횟수를 기록한다.
- Claude Code 로그인 환경과 Windows 설치/PowerShell 실행을 확인한다. 실행 환경을 사용할 수 없으면 실패가 아니라 `미측정`으로 남기고 지원 범위를 좁혀 쓴다.

### 6단계 — 출시 판정

- `[x]` **plugin-only native bundle CI:** PR #13의 run `46799642816` 및 이전 계획 갱신 커밋 뒤의 재실행 `46801277686`에서 Windows, macOS arm64, macOS Intel의 실행 파일 smoke, 설정/모델 카탈로그, plugin/package/archive, OpenCode preparation/read redirection 통합 검사와 artifact upload가 통과했다. [최신 재실행](https://github.com/winter0123/tokensaver-docs/actions/runs/46801277686)
- `[x]` **Python 테스트 matrix:** Ubuntu·macOS·Windows × Python 3.11·3.13가 PR #13에서 통과했다. 이는 제품 배포/호스트 실사용/비용 성공을 뜻하지 않는다.
- `[ ]` 1~5단계의 정확도, 성공률, 비용, 실패율과 지원 범위를 하나의 최종 보고서에 합친다. 조건별 반복 수, 중앙값/범위, 제외 사유, 미측정 항목을 명시한다.
- `[ ]` 실제 사용자 대화에서 같은 답 품질을 유지하면서 총사용량이 반복적으로 줄어든 호스트/시나리오만 출시 통과로 판정한다. 설명되지 않은 후속 턴 역전이 남으면 자동 토큰 최적화 출시를 보류한다.

### 2026-11-30 — 설치 번들에 호스트별 스킬이 정확히 들어가는지 보강

- `scripts/package_plugins.py`는 Codex/Claude 번들에는 `plugins/skill/SKILL.md`, OpenCode 번들에는 `plugins/opencode/skills/tokensaver-docs/SKILL.md`를 복사하도록 수정했다. 이전에는 OpenCode 번들에도 Codex/Claude 공통 스킬이 들어가 OpenCode 모델 선택/질문 UI 안내가 빠질 수 있었다.
- `tests/test_plugin_packages.py`는 패키징 결과의 스킬 파일이 해당 호스트 원본과 일치하고, OpenCode 번들에 TokenSaver 서비스 선택 및 same-session follow-up 지침이 포함되는지 확인한다.
- 검증: 커밋 `58027e49ff82899ebbc372674bf264862b2ae4ce`의 GitHub Actions 6개 조합 통과. Ubuntu Python 3.13 기준 347 tests, 11 environment skips. [Actions](https://github.com/winter0123/tokensaver-docs/actions/runs/46356451532)
- 한계: 이는 fixture binary를 이용한 package/manifest 테스트다. 실제 PyInstaller/Bun build, release archive 생성, 각 OS 설치 후 호스트에서 새 세션을 실행하는 작업은 별도의 수동 `plugin-build` workflow 및 사용자 환경에서 해야 한다.

## 반복 실험 기록 양식

각 호스트/조건/반복마다 아래 항목을 채우고 원시 로그 경로를 남긴다.

| 필드 | 값 |
|---|---|
| 실행 ID / 날짜 |  |
| 호스트 및 버전 |  |
| OS / CPU |  |
| 모델 / effort |  |
| 플러그인·스킬·MCP 목록 |  |
| 설치/훅 신뢰/권한 상태 |  |
| 문서 유형·크기·해시 |  |
| 시나리오 ID (U1~U6) |  |
| archive/Markdown/asset 생성 경로 |  |
| 질문별 정답·누락된 예외 |  |
| 질문별 input/output/reasoning/cache 토큰 |  |
| 훅/도구/재변환/이미지 분석 횟수 |  |
| 원문/근거/호스트 안내 추가량 |  |
| 새 대화 재검색 결과 |  |
| 실패/수동 개입/미측정 사유 |  |
| 원시 로그/스크립트 위치 |  |

## 진행 로그

아래는 실행 당시의 기록이다. 최신 상태와 다음 실행 순서는 문서 상단의 **현재 판정** 및 **남은 작업 실행 순서**를 따른다. 이후에 결과가 바뀐 과거 판단은 지우지 않고, 후속 기록에서 갱신됐다고 표시한다.

### 2026-11-30 — Codex 첫 질문 경로 감지 범위 보강

- Codex의 `UserPromptSubmit` 단위 테스트에 프로젝트 상대경로와 프로젝트 내부 절대경로를 추가하고, 프로젝트 밖 절대경로가 차단되는지 확인한다.
- 사용자 프롬프트에 파일 경로가 없는 첨부 질문은 훅이 파일을 추측하지 않고 빈 결과를 반환하는 테스트를 추가했다.
- 공식 Codex 훅 입력 문서에는 별도 attachments 필드가 없고 `transcript_path`는 비안정 인터페이스라고 명시돼 있다. 이 경로 없는 첨부 흐름은 실제 Codex 앱의 스킬/첨부 처리로 확인할 때까지 미측정이다.

### 2026-11-30 — Codex 훅 신뢰 상태 검증 기준 추가

- 기본 프로젝트 활성화는 Codex 훅 파일을 만들지 않고, \`codex_project_hooks=True\`가 전달된 경우에만 \`.codex/hooks.json\`에 \`UserPromptSubmit\`과 \`Stop\` 핸들러를 기록하는 회귀 테스트를 추가했다.
- 테스트는 훅 등록이 Codex 프로젝트 신뢰나 훅 승인 상태를 자동으로 부여하지 않는다는 경계를 확인한다. 테스트 이름은 \`test_codex_project_hook_registration_is_opt_in_and_does_not_grant_trust\`다.
- 영어/한국어 상세 사용법에 설치, 프로젝트 훅 등록, 프로젝트 신뢰, \`/hooks\`의 훅 검토·활성화를 별도 상태로 설명했다.
- 현재 완료된 것은 설정 코드·문서·단위 테스트다. 깨끗한 실제 Codex 사용자 설정에서 각 상태를 실행하고 첫 모델 요청에 훅이 반영되는지 확인한 것은 아직 미측정이다.

### 2026-11-30 — Codex rollout 계측 도구 추가

- scripts/analyze_codex_rollout.py와 tests/test_codex_rollout.py를 추가했다. 누적 토큰 차분, 턴별 사용량, 조건별 반복 통계, 로그 오류/중단 구분을 지원한다.
- 보고서에는 원문 프롬프트·응답·로컬 경로·도구 인수를 넣지 않는다. 집계 토큰의 구성요소별 정확한 분해는 불가능하다고 명시하고, 로그에 남은 일부 문자열 길이만 보조지표로 기록한다.
- 이 변경은 실제 A~D 실행 결과가 아니다. 사용자의 Codex CLI/데스크톱 세션 로그를 이 환경에서 직접 읽거나 실제 모델 대화를 실행할 수 없으므로 조건별 토큰 비용과 원인은 여전히 미측정이다.
- Codex rollout 분석기 전용 테스트를 11개까지 확장했고, 핵심 분석기/요약 예산 변경은 GitHub Actions Ubuntu·macOS·Windows × Python 3.11·3.13의 6개 조합에서 통과했다. 결과: https://github.com/winter0123/tokensaver-docs/actions/runs/46340334427. 후속 Codex 훅 등록 테스트와 문서 커밋의 전체 매트릭스는 별도 실행 중이다. 실제 Codex 호스트 실험 및 조건 A~D 원시 로그 분석은 여전히 미실행이다.
- 다음 작업은 깨끗한 설정으로 A~D 각각 새 대화 3회 이상을 실행하고, 동일 모델·effort·문서·질문 및 설치/훅 신뢰 상태를 기록한 뒤 redacted JSON 결과를 비교하는 것이다.

### 2026-11-30 — 기준선 기록

- 사용자 제공 Codex 질문별 비용 역전과 22,550자 호스트 문맥 단서를 기록했다. 원시 로그의 항목별 토큰 분리는 아직 없다.
- 출시 기록에 Codex/OpenCode 단일 10회 시험이 있고, OpenCode 단일 Markdown에서 32.6% 감소가 관측됐다. 둘 다 조건별 한 번의 시험이라 반복 통계가 아니다.
- OpenCode 복수 Markdown/inline 첨부 및 bounded evidence의 자동화 테스트가 추가돼 있다. 실제 호스트 범위는 단일 Markdown 실험 수준이다.
- 마지막 자동화 suite 결과: `tests` 300 passed, 4 skipped. 실제 Claude 대화, Codex 데스크톱 첨부, PDF/복수 문서/프로젝트 밖 첨부, Codex 비용 분해는 미완료다.
- 다음 우선순위는 **6절의 Codex 대조 실험**이다. 원인을 나누기 전에 후속 토큰 차이를 검색/요약/reader 개선의 성공으로 해석하지 않는다.


### 2026-11-30 — 기능 브랜치 네이티브 번들 빌드·릴리스 조립 검증

- `.github/workflows/plugin-build-branch-validation.yml`을 추가했다. 기능 브랜치에서 실행 파일·플러그인·스킬·에셋·매니페스트·라이선스·빌드 스크립트·테스트 등 패키징 입력이 바뀌면 기존 `plugin-build.yml`을 재사용해 macOS arm64, macOS Intel, Windows x64의 실제 빌드를 실행한다. 공개 릴리스 생성은 하지 않는다.
- 빌드가 모두 끝나면 세 OS의 아티팩트에서 에이전트별 ZIP 9개를 받아 `scripts/prepare_release.py`로 실제 검증·조립한다. 결과는 통합 ZIP 3개, 에이전트별 ZIP 9개, 체크섬 및 설치 파일을 포함하는 7일 보관 preview 아티팩트로 올린다.
- 첫 실행 `46369840903`에서는 macOS arm64와 Intel의 실행 파일·플러그인 패키징이 통과했다. Windows도 실행 파일 생성, 기본 설정·모델 카탈로그 확인, ZIP 생성까지 통과했으나 OpenCode 회귀 테스트의 고정 경로 `/tmp/내 계약서.pdf` 가정 때문에 마지막 단계에서 실패했다. 해당 테스트를 Node의 `os.tmpdir()`과 `path.join()`으로 바꿔 Windows 경로를 포함한 플랫폼별 경로를 사용하게 했다.
- 다음 Intel 실행 `46370231883`에서 CMake/Whisper 컴파일은 통과했지만 tokenizer vocab 다운로드 도중 외부 DNS 조회가 일시 실패했다. `scripts/build_standalone.py::download_with_retries`에 네트워크 오류 최대 5회 재시도(1/2/4/8초 간격)를 추가하고, HTTP 오류는 재시도하지 않도록 했다. `tests/test_build_standalone.py`에 일시 오류 후 성공, HTTP 오류 즉시 반환, 재시도 5회 한도 테스트 3개를 추가했다.
- 검증: 재시도 구현 전 커밋의 소스 테스트 6개 OS/Python 조합 통과(`46371510077`), 기능 브랜치 번들·아카이브 통합 실행은 현재 최신 코드에서 재실행 중이다. 최신 소스 테스트 `46371526770`, 최신 네이티브 빌드 및 실제 ZIP 조립 `46371526774`는 완료 전이므로 통과 처리하지 않는다.
- 한계: CI에서 만든 실행 파일은 각 OS/CPU의 빌드 산출물이다. 사용자 PC에 실제 설치해 Codex/Claude Code/OpenCode가 등록·로드하는지, 실제 질문·문서 변환이 되는지, Codex A~D 토큰 실험을 수행한 결과는 아니다.


### 2026-11-30 — Windows JSON 경로 테스트 수정 및 최신 소스 CI

- Windows 네이티브 스모크 테스트에서 두 번째 실패를 추적했다. 플러그인은 문서 경로 목록을 JSON으로 컨텍스트에 넣기 때문에 Windows의 역슬래시가 JSON 규칙에 따라 이스케이프된다. 테스트도 원시 경로 부분 문자열이 아니라 `JSON.stringify([path])`를 검사하도록 바꿨다.
- 최신 소스 커밋 `67a8fff865dc38e91da43eb71504c24cf514ab3d`의 일반 CI는 Ubuntu/macOS/Windows × Python 3.11/3.13, 총 6개 조합 모두 통과했다. Windows Python 3.13 기준 350개 테스트가 실행됐다.
- 최신 플랫폼 번들 실행 `46372153730`은 macOS arm64, macOS Intel, Windows x64에서 실행 파일·OpenCode 플러그인 회귀 테스트를 진행 중이다. 이전 실행은 Windows의 오래된 경로 assertion 때문에 실패했으므로, 최신 실행이 끝나기 전에는 Windows 번들 또는 통합 아카이브 검증을 완료로 표시하지 않는다.


### 2026-11-30 — Windows 통합 설치기 에이전트 검색 수정

- Windows 통합 ZIP의 PowerShell 설치기에서 사용 가능한 CLI 목록과 최종 설치 대상 목록을 배열 리터럴 내부에 파이프라인을 넣어 작성한 오류를 수정했다. 기존 형태는 PowerShell 파이프라인이 마지막 배열 원소에만 적용될 수 있어 Claude Code/Codex 탐색 및 복수 선택 설치가 누락될 수 있었다.
- 전체 에이전트 배열을 먼저 만든 뒤 `Where-Object`/`ForEach-Object` 파이프라인에 전달하도록 변경했다.
- 회귀 테스트 `test_windows_launcher_filters_the_complete_agent_list`를 추가했다.
- 코드 커밋: `ccb089e391d6a32f1f83e1fbd855fb379c575e57`; 테스트 커밋: `ea85c03ef3ea8b05da2dbef00a4be77cb563eab8`.
- 일반 테스트와 네이티브 번들/통합 ZIP 검증은 최신 커밋에서 GitHub Actions 실행 대기 중이다. CI 완료 전 통과로 표시하지 않는다.


### 2026-11-30 — OpenCode 세션 요청 상태 메모리 상한

- OpenCode 플러그인의 모듈 전역 `requestBySession` Map이 세션이 끝나도 정리되지 않아 장시간 실행하는 서버에서 과거 세션의 프롬프트·요청 상태가 계속 남을 수 있는 점을 보완했다.
- 최근 사용한 세션을 우선 유지하는 LRU 방식으로 최대 128개 세션만 보관한다. 새 세션이 상한을 넘으면 가장 오래 사용한 세션 상태를 제거하며, 기존 세션을 다시 조회하거나 갱신하면 최근 항목으로 이동한다. 같은 세션의 후속 질문·변환 승인 흐름은 유지한다.
- 회귀 테스트 `test_v2_session_request_state_is_bounded_without_losing_recent_sessions`는 129개 세션을 만든 뒤 가장 오래된 세션의 문맥은 제거되고 가장 최근 세션의 변환 지침은 유지되는지 확인한다.
- 코드 커밋: `9be1359a2cbf0b72a55819284b6fd2910bb5bbbe`; 테스트 커밋: `67ba9c44316cb15bd4530677db29462f817a5405`.
- 검증 상태: 변경 후 GitHub Actions 결과 대기 중이다. 이 수정은 플러그인 프로세스의 메모리 상한만 보완하며, 실제 OpenCode 호스트의 요청 토큰·응답 품질·실사용 세션 종료 동작을 검증한 것은 아니다.


### 2026-11-30 — Codex 보관본의 원본 이동 후 후속 질문 검증 추가

- 계획 4절의 원본 이동 시나리오를 Codex 세션 훅 수준에서 직접 검증하도록 `test_same_session_follow_up_uses_archive_after_original_is_moved`를 추가했다. 첫 질문에서 원본을 archive한 뒤 원본 파일명을 바꾸고, 같은 세션의 후속 질문이 이동 전 archive version을 사용해 답 근거를 반환하는지 확인한다. 근거의 원본 표기는 archive에 기록된 기존 상대경로를 유지하며 새 파일명으로 잘못 바뀌지 않아야 한다.
- OpenCode 세션 메모리 상한 회귀 테스트 `test_v2_session_request_state_is_bounded_without_losing_recent_sessions`는 Ubuntu·Python 3.11 전체 테스트 실행에서 통과했다([Actions run 46387135248](https://github.com/winter0123/tokensaver-docs/actions/runs/46387135248)). 이 테스트는 129개 세션 입력 후 가장 오래된 세션 상태가 제거되고 최신 상태가 남는지 확인한다.
- Codex 원본 이동 후속 테스트의 최신 수정 커밋 `df5424cb8f44150118bcef00a682e575153361d8`은 전체 OS/Python 매트릭스 및 네이티브 번들 CI 대기 중이다. 통과 전 완료로 표시하지 않는다.


### 2026-11-30 — 회귀 테스트 기준선 현행화

- 현재 기능 브랜치 트리에는 과거 수집 오류를 일으켰던 `qa/official-docs-20261105/test_audio_url.py` 경로가 없다. 따라서 그 오류를 현재 제품 테스트 suite의 지속 실패로 기록하지 않도록 기준선 설명을 수정했다.
- 최신 확인된 전체 회귀 실행은 6개 OS/Python 조합 모두 성공했다. Ubuntu Python 3.11 기준 352 tests, 11 environment skips 및 `pip check` 성공이다. 실제 호스트 실험 미완료 상태는 그대로 유지한다.


### 2026-11-30 — Codex A~D 비교기 독립 표본·턴별 계측 게이트 강화

- 비교기는 이제 A/B/C/D 조건 사이에서도 세션 해시가 서로 겹치지 않는지 검사한다. 각 조건 내부의 중복 검사만으로는 동일한 세션 로그를 조건만 바꿔 재사용하는 잘못된 비교를 막을 수 없었다.
- 각 세션에서 전체 입력·총 토큰 계측 필드가 모두 존재해야 하며, 각 턴마다 최소 3개 독립 세션의 총 토큰 측정값이 있어야 비교를 진행한다. 일부 턴의 사용량이 빠진 채 조건별 총합만 비교되는 상황을 거부한다.
- 회귀 테스트 3개를 추가했다: 조건 간 동일 세션 재사용 거부, 턴별 총 토큰 표본 3개 미만 거부, 필수 input usage 누락 거부.
- 이 변경은 분석 도구의 잘못된 비교 승인 방지다. 실제 Codex A~D 실행 데이터가 없으므로 토큰 절감 결과를 새로 주장하지 않는다. CI는 커밋 `7cdfe891d742fdd77de262da47ec67a5c5b9c327`에서 대기 중이다.

### 2026-11-30 — 최신 OS별 네이티브 빌드 및 통합 패키지 검증 완료

- 기능 브랜치 HEAD `bcbbd411d08779f9e878fd8a16c86463e6b44955`의 소스 테스트 Actions run `46387697464`가 Ubuntu·macOS·Windows × Python 3.11·3.13 6개 조합 모두 성공했다.
- 네이티브 번들 Actions run `46387697493`에서 macOS ARM64, macOS Intel, Windows x64 빌드가 모두 성공했고, 후속 `validate-release-assembly`도 성공했다. 세 플랫폼 아티팩트에서 통합 ZIP 3종, 에이전트별 ZIP 9종 및 체크섬을 포함한 preview 아티팩트가 생성됐다. Preview는 공개 릴리스가 아니며 7일 보관이다.
- 이는 CI에서의 빌드·실행 파일 스모크 테스트·패키지 조립 통과다. 사용자 PC에 설치해 Codex/Claude Code/OpenCode가 실제 등록·로드하는지, 실제 문서 질의가 되는지는 여전히 수동 호스트 검증이다.


### 2026-11-30 — Codex 비교기 검증 완료

- 비교기 독립 표본·턴별 계측 검증 커밋 `7cdfe891d742fdd77de262da47ec67a5c5b9c327`의 Actions run `46390852512`가 6개 OS/Python 조합 모두 통과했다.
- 신규 회귀 테스트는 A~D 조건 간 동일 세션 재사용, 턴별 총 토큰 표본 부족, 필수 입력 토큰 계측 누락을 거부한다. Ubuntu/macOS 각 조합과 Windows에서도 전체 suite 356개가 실행됐고, Windows는 실행 파일 등 환경 의존 테스트 56개를 skip했다. 모든 조합에서 `pip check`도 성공했다.
- 이 결과는 비교기 검증 통과다. A~D 실제 로그를 확보한 것이 아니므로 실험 실행/절감 결과는 미측정이다.


### 2026-12-01 — Codex A~D 비교 보고서의 입력 토큰 표본 검증 보강

- 비교 보고서 검증기는 이제 각 세션의 모든 턴에서 `total_tokens`와 `input_tokens` 필드가 모두 관측됐는지 확인한다.
- 세션별 요약 및 턴별 요약의 표본 수가 실제 유효 세션 수와 정확히 일치해야 비교가 진행된다. 보고서에 적힌 세션 수와 실제 `runs` 배열의 개수도 대조한다.
- 회귀 테스트 4개를 추가해 턴별 입력 토큰 누락, 개별 세션 턴의 입력 계측 누락, 입력 요약 표본 부족, 보고서 세션 수 불일치를 거부한다.
- 이 보강은 실제 A~D 로그가 들어왔을 때 불완전한 입력 토큰 데이터로 절감 결론을 내리지 않도록 하는 검증기 개선이다. 실험 데이터 수집 및 절감 판정은 여전히 미측정이다.


### 2026-12-01 — OpenCode 연구 세션 상태 메모리 상한

- OpenCode V2의 연구 라우팅 세션 Map에도 최대 128개 세션의 LRU 상한을 적용했다. 기존 요청 상태 Map과 동일한 공통 세션 상태 helper를 사용해 조회 시 최근 사용 순서를 갱신하고, 초과 시 가장 오래 사용하지 않은 세션을 제거한다.
- V1 연구 라우팅 Map에도 같은 제한 helper를 적용해 세션 종료 이벤트가 누락되더라도 메모리가 무한히 누적되지 않도록 했다.
- 회귀 테스트 `test_v2_research_session_state_is_bounded`는 129개 연구 세션을 생성해 가장 오래된 상태는 제거되고 가장 최근 상태의 연구 안내는 유지되는지 확인한다.
- 이 변경은 플러그인 프로세스의 세션 상태 상한이다. 실제 OpenCode 호스트의 장시간 세션 이벤트 발생 빈도와 요청 토큰은 별도 실사용 검증이 필요하다.


- 후속 CI에서 새 검증이 예상대로 작동하는 것을 확인했으나, 기존 테스트의 오류 문자열 기대값과 세션 수 오류의 검증 순서가 맞지 않아 두 테스트가 실패했다. 비교기 검증을 약화하지 않고, 보고서 내부 세션 수 불일치를 최소 표본 수 검사보다 먼저 판정하도록 순서를 조정하고 테스트 기대값을 현재 검증 메시지에 맞췄다.


- 후속 전체 테스트에서 최소 3개 세션 미달 테스트의 픽스처가 실제 2개 실행이 아니라 요약 숫자만 줄여 세션 수 불일치 오류를 먼저 발생시키는 점을 수정했다. 테스트는 이제 유효 세션 2개인 정상 형태의 보고서로 최소 표본 수 게이트를 별도 검증한다.


### 2026-12-01 — OpenCode V1 연구 세션 상한 회귀 테스트

- V1 플러그인의 연구 세션 상태도 V2와 같은 LRU 상한 helper를 사용하므로, 이를 직접 검증하는 `test_v1_research_session_state_is_bounded`를 추가했다.
- 프로젝트 설정의 실경로 표기가 OS별로 달라지지 않도록 테스트는 새 프로젝트의 직접 저장 경로를 사용한다. 129개 세션을 순서대로 생성하고, 첫 세션의 연구 안내는 제거되고 마지막 세션의 안내는 유지되는지 확인한다.
- 이 테스트는 V1/V2 두 경로의 상한 동작을 분리 검증하며 실제 호스트의 세션 종료 이벤트나 모델 요청 계측을 대신하지 않는다.


### 2026-12-01 — Codex 비교기의 선택 토큰 지표 부분 표본 표시

- 출력·추론·캐시 토큰은 CLI 버전과 로그 형태에 따라 일부 환경에서 계측되지 않을 수 있어 A~D 비교의 필수 게이트는 총 토큰과 입력 토큰으로 유지한다.
- 다만 선택 지표가 일부 세션에만 존재할 때 그 부분 표본 중앙값을 전체 세션의 결과처럼 보이게 하지 않도록 변경했다. 모든 세션 값이 있는 경우에만 중앙값과 조건 간 차이를 출력하고, 부족하면 중앙값은 `null`로 두며 관측 표본 수를 별도로 기록한다. 턴별 결과도 같은 규칙을 적용한다.
- 회귀 테스트는 선택 지표의 요약/턴별 표본 수가 3개 미만일 때 중앙값·대조 차이가 숨겨지고 실제 표본 수만 표시되는지 확인한다.


### 2026-12-01 — Codex 응답별 사용량 필드의 누락값 오인 방지

- `last_token_usage`가 존재하면 실제 집계값은 해당 응답별 객체에서 가져오는데, 필드 존재 여부는 `total_token_usage`까지 합집합으로 계산하던 불일치를 수정했다.
- 이제 계측 가능 필드는 선택된 실제 값 출처와 일치한다. 응답별 객체에 없는 입력/출력 필드를 누적 snapshot에만 있다고 해서 해당 응답의 사용량 0으로 계측된 것으로 취급하지 않는다. 필수 입력/총 토큰 필드가 빠지면 해당 실행은 A~D 비교 표본에서 제외된다.
- 회귀 테스트 `test_cumulative_usage_does_not_fill_missing_per_response_fields`는 응답별 사용량에 총 토큰만 있고 누적 사용량에 입력/출력 토큰이 있는 로그를 만들어, 필수 input 계측이 불완전한 실행으로 거부되는지 확인한다.


- A~D 비교기는 이제 각 개별 세션의 모델 메타데이터가 정확히 하나의 모델을 가리키는지도 검사한다. 같은 실행 안에서 모델을 전환한 세션은 다른 조건과 동일 모델 비교를 보장할 수 없으므로 거부한다. 관련 회귀 테스트 `test_rejects_a_session_that_switched_models_mid_run`를 추가했다.


### 2026-12-01 — 최신 비교기·OpenCode 메모리 변경의 CI 최종 확인

- 최신 소스 기준 HEAD: `9089c7d26dbbcae2f09b4a7de5c7e2b95628f8e9`.
- 전체 자동화 테스트 run `46540292304`: Ubuntu·macOS·Windows × Python 3.11·3.13 총 6개 조합 모두 통과.
- 네이티브 번들 run `46540292374`: macOS ARM64, macOS Intel, Windows x64 빌드 및 각 번들 실행 smoke test, OpenCode 준비·읽기 리다이렉션, 통합 릴리스 아카이브 검증까지 모두 통과.
- CI preview artifacts: 플랫폼별 3개 에이전트 ZIP과 통합 release preview artifact 생성. 이는 공개 릴리스나 사용자 PC 설치 검증이 아니다.
- 실제 Codex/OpenCode/Claude Code 설치·호스트 등록·새 세션 질의, 실제 모델 답변 정확도, A~D/E 조건별 반복 토큰 측정, OpenCode 1/3/10턴 계측은 미완료로 유지한다. CI 통과를 실제 호스트 사용 검증 또는 토큰 절감 성과로 간주하지 않는다.
- Actions: [Tests 46540292304](https://github.com/winter0123/tokensaver-docs/actions/runs/46540292304), [Feature branch plugin bundle validation 46540292374](https://github.com/winter0123/tokensaver-docs/actions/runs/46540292374).

### 2026-12-01 — Codex 마켓플레이스 등록 카탈로그 보존

- Codex 플러그인 설치기가 재설치 때 마켓플레이스 카탈로그를 번들 템플릿으로 통째로 덮어쓰던 경로를 수정했다. 동일 마켓플레이스의 기존 상위 메타데이터와 다른 플러그인은 보존하고 TokenSaver Docs 항목의 설치 경로만 갱신한다.
- 기존 카탈로그가 다른 마켓플레이스이거나 구조가 잘못된 경우 자동으로 덮어쓰지 않고 중단한다. 등록 명령 실패 시 변경 전 카탈로그를 복원한다.
- 설치 회귀 테스트에 Codex 성공 등록·반복 설치 멱등성, 다른 플러그인/사용자 메타데이터 보존, 등록 실패 복구, 타 마켓플레이스 덮어쓰기 차단을 추가했다. Claude 등록 실패 롤백 fixture도 실제 마켓플레이스 구조를 사용하도록 정정했다.
- 코드 커밋 `2efa082d5847bf87c8949fbd7dfcf07b5e83081b`의 전체 테스트 run `46549285107`은 Ubuntu·macOS·Windows × Python 3.11·3.13의 6개 조합 모두 통과했다. [Tests](https://github.com/winter0123/tokensaver-docs/actions/runs/46549285107)
- 네이티브 번들/실행 파일 검증 run `46549284911`은 macOS ARM64, macOS Intel, Windows x64 3개 빌드와 통합 릴리스 아카이브 검증이 모두 성공했다. [Feature branch plugin bundle validation](https://github.com/winter0123/tokensaver-docs/actions/runs/46549284911)
- 한계: Codex CLI 명령은 모의 실행으로 설치기 로직만 검증했다. 실제 Codex CLI의 마켓 등록, 프로젝트 신뢰 선택, `/hooks`의 훅 승인 및 새 대화 질의는 실제 사용자 환경에서 별도로 확인해야 한다.

### 2026-12-01 — Codex DOCX+Markdown 혼합 비교 회귀 테스트

- Codex 직접 경로 훅에 `test_codex_prompt_compares_docx_and_markdown_sources`를 추가했다. DOCX와 Markdown을 동시에 지정하면 두 출처 파일이 모두 근거 응답에 포함되고 각 문서의 예외 문구가 보존되며, 보관 버전 2개가 생성되는지 검증한다.
- 질문은 예외 비교를 요청하므로 환불 기한·세율 등 질문하지 않은 항목까지 반드시 반환하리라고 가정하지 않도록 검증 범위를 조정했다. Markdown fixture의 줄바꿈 인코딩도 CI 실패 로그를 통해 수정했다.
- 최종 코드·테스트 HEAD `bf6db498a8903a86405eac0ae6d49c6b7a82c67f`의 전체 테스트 run `46550257861`: Ubuntu·macOS·Windows × Python 3.11·3.13 총 6개 조합 모두 통과. [Tests](https://github.com/winter0123/tokensaver-docs/actions/runs/46550257861)
- 설치기 소스 커밋 `2efa082d5847bf87c8949fbd7dfcf07b5e83081b`의 네이티브 번들 run `46549284911`: macOS ARM64·Intel, Windows x64 빌드, 각 번들 smoke test, OpenCode 준비·읽기 리다이렉션 및 통합 아카이브 조립 모두 통과. 이후 `bf6db49`까지의 차이는 테스트 코드만 포함한다. [Feature branch plugin bundle validation](https://github.com/winter0123/tokensaver-docs/actions/runs/46549284911)
- 이 테스트는 자동화된 로컬 근거 경로의 회귀 검증이다. 실제 Codex 호스트에서의 훅 승인·실제 모델의 비교 답변 정확도는 아직 확인하지 않았다.

### 2026-12-01 — Codex 훅 API 기반 설치 확인 절차 및 첨부 경로 한계

- 현재 Codex CLI 공식 참조에서 `codex plugin marketplace list`, `codex plugin list --json`, `codex plugin marketplace add`, `codex plugin add` 명령을 확인했다. 앱 UI의 `/plugins`는 설치 상태, `/hooks`는 각 이벤트의 non-managed hook 검토·신뢰·활성화에 사용한다.
- `UserPromptSubmit` 훅 입력 스키마에는 `prompt`, `cwd`, `session_id` 등은 있지만 별도 첨부 목록이나 첨부 경로 필드는 없다. `transcript_path`는 있을 수 있으나 transcript 형식은 안정된 API가 아니므로 첨부 자동 검색에 의존하지 않는다.
- 따라서 프롬프트 텍스트에 경로가 없는 Codex 첨부는 현재 프로젝트 경로 훅만으로 자동 식별할 수 없다. 명시적 프로젝트 상대경로 또는 TokenSaver 문서 도구를 사용하는 경로만 지원 범위로 기록한다.
- 근거: [Codex CLI reference](https://learn.chatgpt.com/docs/cli/reference), [Codex Hooks input/output](https://learn.chatgpt.com/docs/hooks), [UserPromptSubmit JSON schema](https://github.com/openai/codex/blob/main/codex-rs/hooks/schema/generated/user-prompt-submit.command.input.schema.json).
- 실제 Codex 앱에서 설치·프로젝트 신뢰·`/hooks` 승인 후 새 대화로 동작하는 것은 여전히 사용자 호스트 검증이 필요하다.

### 2026-12-01 — Codex 플러그인 활성화와 훅 신뢰 분리

- Codex 앱에서 /plugins는 플러그인의 설치·활성화 상태를 확인하는 곳이며, 비활성 플러그인은 선택 후 Space로 켠다. /hooks는 훅 정의 자체를 검토하고 신뢰하는 별도 단계다.
- 플러그인에 번들된 훅도 일반 비관리 훅과 같은 trust-review 절차를 거친다. 설치·활성화 성공이나 훅 설정 파일의 존재만으로 실행 가능하다고 판정하지 않는다. 플러그인 업데이트로 훅 스크립트가 바뀌면 다시 검토해야 할 수 있다.
- 참고: [Codex developer commands](https://learn.chatgpt.com/docs/developer-commands?surface=cli), [Codex Hooks — plugin-bundled hooks and trust review](https://learn.chatgpt.com/docs/hooks), [Plugin packaging](https://developers.openai.com/plugins/build/plugins).
- 실제 환경에서 플러그인이 enabled 상태인지, /hooks 검토·신뢰가 완료되는지, UserPromptSubmit/Stop이 새 대화에서 실행되는지는 사용자 Codex 호스트에서 확인해야 한다.

### 2026-12-01 — Codex 번들 훅과 프로젝트 훅의 이벤트 차이

- 패키징 코드(`scripts/package_plugins.py`)를 재확인했다. Codex marketplace 플러그인 번들 `hooks/hooks.json`에는 `UserPromptSubmit`만 포함된다.
- 별도 프로젝트 설정을 활성화하는 `knowledge enable --codex-project-hooks` 경로는 `.codex/hooks.json`에 `UserPromptSubmit`과 `Stop` 두 이벤트를 등록한다. 두 설치 경로의 이벤트 구성을 같다고 안내하지 않도록 고쳤다.
- Codex 앱에서는 `/plugins`로 플러그인 설치·활성화, `/hooks`로 훅 정의 검토·신뢰를 각각 확인한다. 프로젝트 훅을 켰다면 프로젝트 `.codex/` 신뢰 여부도 별도 확인한다.
- 소스 근거: `scripts/package_plugins.py`, `tokensaver_docs/knowledge.py::configure_project_hooks`; 공식 안내: [Codex Hooks](https://learn.chatgpt.com/docs/hooks), [Codex plugin packaging](https://developers.openai.com/plugins/build/plugins).

### 2026-12-01 — Codex 두 번째 등록 단계 실패 시 카탈로그 롤백

- `test_codex_plugin_install_failure_restores_catalog_after_marketplace_add`를 추가했다. 첫 번째 `codex plugin marketplace add` 호출은 성공하고 두 번째 `codex plugin add tokensaver-docs@tokensaver-docs-marketplace`가 실패하는 상황을 재현한다.
- 두 번째 명령에서 예외가 발생해도 설치 전 마켓플레이스 카탈로그가 바이트 단위로 원상 복구되는지, 두 명령이 예상 순서와 인수로 호출되는지 확인한다.
- 테스트 커밋 `fdf25a78d33c39eac2aea21bbefda3a7b6c1a133`의 Tests run `46551902491`에서 Ubuntu·macOS·Windows × Python 3.11·3.13 전 6개 조합 및 `pip check`가 모두 통과했다. [Tests](https://github.com/winter0123/tokensaver-docs/actions/runs/46551902491)
- 이 수정은 테스트만 추가했으며 설치기 생산 코드는 앞서 네이티브 빌드·통합 아카이브 검증을 통과한 `2efa082`와 동일하다. 실제 Codex CLI 설치 및 앱에서의 trust/enable 동작은 별도 호스트 시험으로 남는다.

### 2026-12-01 — Codex 호스트 검증 절차와 최신 HEAD CI

- 최신 HEAD `8f71049ca2d05fdc7794edb92f3370f25a5714f3`의 Tests run `46552675504`에서 Ubuntu·macOS·Windows × Python 3.11·3.13 전 6개 조합이 모두 통과했다. [Tests](https://github.com/winter0123/tokensaver-docs/actions/runs/46552675504)
- 동일 생산 코드(테스트·문서만 후속 변경)의 네이티브 빌드 run `46551902489`는 macOS ARM64·Intel, Windows x64 빌드 3개와 `validate-release-assembly` 통합 아카이브 검증까지 모두 성공했다. [Bundle validation](https://github.com/winter0123/tokensaver-docs/actions/runs/46551902489)
- 플랫폼 아티팩트: `tokensaver-docs-plugins-macOS-ARM64` (ID `15442405038`), `tokensaver-docs-plugins-macOS-X64` (ID `15441817553`), `tokensaver-docs-plugins-Windows-X64` (ID `15442515625`).
- 통합 미리보기 아티팩트 `tokensaver-docs-feature-release-preview` (ID `15442160703`, 약 838 MB)는 2026-12-08 만료다. 이 미리보기는 생산 코드가 현재와 동일한 `fdf25a7` 기준이며, 이후 변경은 문서뿐이다. 최신 HEAD의 테스트도 별도 run에서 완료되면 이 기록을 보완한다.
- 사용자 Codex 호스트 검증 순서와 예상 검증 문구를 위의 `Codex 실제 호스트 smoke test` 절에 추가했다. 실제 설치·플러그인 활성화·훅 신뢰·첫 요청/후속 요청은 여전히 실행 결과를 받아야 완료 처리할 수 있다.

### 2026-12-01 — 기존 구현 항목의 진행 상태 재분류

- 계획서의 미완료 목록을 현재 기능 브랜치 코드와 회귀 테스트에 다시 대조했다. 코드 경로와 자동화 테스트가 이미 존재하는데도 실제 호스트 확인 전이라는 이유로 `[ ]`로 남아 있던 항목을 `[~]`로 고쳤다.
- 재분류한 항목: OpenCode 새 대화의 기존 연구 archive 검색(U5), Codex 같은 세션에서 원본 파일 이동 후 archive 근거 재사용, OpenCode 이미지 모델 미지원 시 모델 변경/`save-path` 선택, 이미지 모델의 일회성 선택과 기본값 저장 구분.
- 각 항목은 관련 함수·호스트 훅·회귀 테스트가 구현돼 있으므로 코드 구현이 빠진 상태는 아니다. 다만 실제 Codex/OpenCode UI에서의 표시, 모델 답변의 정확도, 설치·권한 상태, 실제 토큰 사용량은 실행하지 않았으므로 `[x]`로 승격하지 않았다.
- 이번 재검토 후 남은 `[ ]` 작업은 실제 Codex/OpenCode/Claude Code 호스트에서의 설치·실행, 첫 모델 요청/request trace 관측, U1~U6 실제 모델 답변 확인, Reader 품질·비용 비교, Codex A~E 반복 대조 실험, 최종 출시 판정 등 실사용 증거가 필요한 작업이다. 실험 결과가 추가 코드 수정을 요구하는 경우만 구현 작업을 다시 연다.
- Codex 첨부 경로가 프롬프트에 노출되지 않는 경우는 현재 `UserPromptSubmit` 입력만으로 식별할 수 없는 호스트 API 제한으로 남긴다. 자동으로 처리된다고 표시하지 않는다.

### 2026-12-01 — 짧은 문서 payload 비교 및 과거 호스트 증거 재분류

- 계획 4절의 짧은 문서 비교를 반복 가능한 오프라인 실행으로 만들기 위해 `benchmarks/short_document_context_demo.py`를 추가했다. 실제 `serialize_context` 응답 크기와, 같은 질문·지시문을 담은 원문/evidence 비교 envelope 추정치를 별도 필드로 계측하며 기간 조건과 예외 문구가 남는지 확인한다. 비교 envelope는 실제 호스트 request trace가 아니다.
- 재현 가능한 상대 출처 경로로 정규화한 합성 짧은 Markdown 결과: 비교용 envelope 추정치는 원문 **118 tokens / 575 bytes**, evidence **101 tokens / 436 bytes**로 각각 **17 tokens(14.4%)**, **139 bytes(24.2%)** 감소했다. 같은 실행에서 실제 `serialize_context` tool-result 문자열은 임시 절대 출처 경로를 포함해 **145 tokens / 467 bytes**였다. 이 tool-result 값은 비교 envelope와 질문/지시문·경로 범위가 달라 직접적인 절감률 비교에 쓰지 않는다. 기간 조건/예외 문구는 evidence와 envelope에 남았다. envelope는 질문·지시문·메타데이터를 같게 둔 합성 비교이며 실제 host request trace가 아니다. 비교 envelope의 출처만 `returns.md`로 정규화했다. 호스트 system prompt·이전 대화·도구 스키마·모델 청구량은 포함하지 않으며 일반 절감률이나 실사용 성과로 계산하지 않는다.
- 관련 실행 안내를 `benchmarks/README.md`에 추가했다. 같은 하네스에서 `./.venv/bin/python benchmarks/short_document_context_demo.py` 실행이 0으로 끝났고, 필수 사실/예외 assertion이 통과했다. 실제 tool-result는 임시 폴더의 절대경로 길이에 따라 달라질 수 있어 비교 envelope 결과와 분리해 표시한다.
- 무시된 QA 작업 디렉터리의 과거 기록도 확인했다. Codex CLI 0.167.0 + TokenSaver 0.4.2에서는 플러그인 도구가 실제 Codex MCP 목록에 나타나지 않아 HTML/이미지 흐름이 PASS가 아니었다. 별도 app-server 설치 A/B는 Codex manifest command 형식이 원인이었음을 밝혔고 제품 패키징 코드 수정 뒤 도구 카탈로그 등록을 확인했으나, 그 재생성 패키지의 실제 문서 변환은 실행하지 않았다. 해당 기록은 `qa/live-final-1619332/actual-codex/report.md`에 있다.
- 같은 과거 QA에서 OpenCode 2.1.3 + 0.4.2 후보는 HTML 변환 및 이미지 선택 전 무호출 안전 경로가 PASS였고, 분석을 선택한 이미지는 결과물이 생성됐지만 호스트 턴 제한시간 초과로 종단 성공 판정은 실패였다. Claude Code 2.1.292 + 0.4.2에서는 HTML 변환 및 이미지 미선택 안전 경로가 PASS였고, 선택 이미지 결과 파일도 생성됐으나 이후 호스트 턴이 예산 오류로 끝나 해당 시나리오는 완전 PASS가 아니다. 근거는 각각 `qa/live-final-1619332/actual-opencode/live-candidate-v042/report.json`, `qa/live-final-1619332/actual-claude/report.md`에 있다. 모두 현재 0.5.8 소스보다 이전 후보이므로 현재 출시 게이트를 통과시킨 근거로 재사용하지 않는다.
- 현재 이 작업 환경의 읽기 전용 CLI 목록에서는 OpenCode 2.4.3에 TokenSaver 플러그인이 없고 Claude Code 2.1.292에는 이전 marketplace 패키지 0.4.0이 enabled 상태다. Codex CLI 0.172.0의 `codex plugin list --json`은 제한 시간 내 결과가 없어 중단했으며 설치 상태를 판정하지 않는다. 최신 checkout 0.5.8의 실제 호스트 흐름을 확인한 결과는 아직 없다.
- 남은 일: 짧은 문서의 실제 호스트 최종 request 비교, 긴 문서/이미지의 실제 사용 토큰, 최신 소스의 호스트 등록 및 U1~U6 정확도, Reader 합산 비용·품질, Codex A~E 반복 실험. 이 benchmark의 절감률을 일반화하지 않고, 호스트 실행 근거로 payload 고정비와 실제 대화 비용의 차이를 확인한다.

### 2026-12-01 — Codex marketplace skill 자동 라우팅 재시험

- 임시 프로젝트에 현재 checkout의 marketplace skill, 합성 `policy.md`, 로컬 source CLI wrapper만 배치하고 문서명·파일 경로를 포함한 자연어 사실 질문을 실행했다. Codex CLI 0.172.0, `gpt-6-luna`, read-only sandbox, `--ignore-user-config` 조건이다. 제품명·도구명을 프롬프트에 넣지 않았다.
- 답변은 정책의 14일 환불 기한과 주문제작품 예외를 맞췄고 파일/행 인용도 제시했다. 그러나 실제 tool/command 기록은 `rg --files`와 `nl -ba policy.md`였으며 TokenSaver `context`/`prepare` 실행은 없었다. 입력 55,308, 출력 249다. 사용한 임시 정책은 합성 데이터다.
- 이 결과는 사용자가 요청한 “플러그인만 연결하면 알아서 토큰을 줄이는” 경로가 현재 Codex marketplace skill 라우팅만으로 보장되지 않는다는 증거다. 답의 정확도는 통과했지만 자동 보관/변환 및 입력 절감은 실패로 분류한다. 입력량은 호스트 시스템/대화 안내를 포함하므로 앞선 0.5.6 실행의 66,353과 직접 비교하지 않는다.
- 이 시험을 계기로 marketplace skill에 일반 사용자 자동 라우팅 지침을 강화하고 `test_marketplace_skill_prioritizes_automatic_document_routing`을 추가했다. 테스트 파일 전체 3개는 통과했으나, 같은 Codex 실행에서 CLI가 계속 선택되지 않아 skill 문구 변경만으로는 문제를 해결하지 못했다.
- 다음 순서: marketplace 배포물에 Codex 자동 훅을 넣을 수 있는 플랫폼 호환 방법을 검증한다. 매 프롬프트마다 네트워크 다운로드를 유발하지 않고, macOS/Windows에서 실행되며, 새 사용자에게 필요한 훅 검토·신뢰 단계를 숨기지 않는지 확인한다. 조건을 만족하는 방식을 찾으면 임시 Codex 설치에서 첫 경로 질문을 재시험한다. 첨부 목록이 Codex 훅 API에 없는 한 경로 없는 데스크톱 첨부는 별도 미해결 항목으로 유지한다.

### 2026-12-01 — Codex marketplace 자동 훅 패키징

- skill-only 라우팅이 두 번 연속 CLI 실행을 유도하지 못해 `.codex-plugin/plugin.json`에 `hooks/hooks.json`을 연결했다. Codex 공식 훅 규격의 `UserPromptSubmit` 이벤트를 사용한다. Windows는 공식 `commandWindows` 대체 실행 규격에 대응한다. 비관리 훅은 설치만으로 실행되지 않고 `/hooks`에서 사용자가 검토·신뢰해야 한다.
- cold-start launcher는 파일 확장자와 문서·조사 관련 표현을 빠르게 확인한다. 관련 없는 첫 프롬프트는 runtime 다운로드 없이 빈 JSON을 돌려보낸다. 이후 runtime이 캐시되면 매 prompt를 로컬 hook에 전달해 파일명 없는 같은 세션 후속 질문도 검색할 수 있게 한다. 문서 질문에서 최초 다운로드는 여전히 GitHub 접근/호스트 실행 허용이 필요할 수 있다.
- 훅에 넣는 bounded archive evidence 앞에 해당 근거를 사용하고 원본/보관본을 다시 열지 말라는 지시를 추가했다. 현재 source CLI의 단독 hook 결과에는 지시문과 정확한 합성 정책 사실이 모두 들어간다. 실제 Codex 모델이 이 지시를 따르는지는 아직 검증하지 못했다.
- 테스트: Codex hook package/macOS launcher 모의검사 및 `knowledge` 회귀 포함 38개 통과. JSON 파싱, shell 문법, `git diff --check` 통과. PowerShell 실행과 Codex plugin manager에서 marketplace 패키지를 설치하고 hook 신뢰를 승인하는 UI 흐름은 이 macOS 작업 환경에서 미검증이다.
- 계속 미완료: (1) hook 지시문 변경 후 동일 조건 Codex 실행에서 원본 직접 열기/중복 CLI 호출이 사라지는지, (2) plugin manager 설치→`/hooks` 검토/신뢰→첫 문서 질문 및 첫 다운로드, (3) 파일첨부만/경로 없는 첨부, (4) OpenCode 최신 plugin 실제 설치, (5) Codex A~E 반복 비용 귀속. hooked prompt token 수를 절감으로 계산하려면 답변 품질과 정확도를 유지하고 원문 재전달이 줄어든 것이 모두 보여야 한다.

### 2026-12-01 — OpenCode 실기 중복 읽기 발견 및 차단

- OpenCode CLI `2.4.3`에서 `--file policy.md` 실제 실행을 했다. 초기 임시 프로젝트에 작업 브랜치 plugin 파일을 복사했지만 SDK `node_modules/@opencode-ai/plugin`을 제공하지 않아 그 복사본은 실제 등록되지 않았다. 이후 `opencode debug config`에서 사용자 전역 `github:winter0123/tokensaver-docs#main::path:plugins/opencode`와 프로젝트 복사본이 동시에 설정돼 있음을 확인했다. 따라서 다음 관측은 전역 main 플러그인의 동작이며 현재 수정 branch의 호스트 검증으로 쓰지 않는다.
- 전역 main을 사용한 `openrouter/baidu/ernie-5.5-flash-preview:free` 실행은 provider 제한 재시도 뒤 답변까지 완료됐다. 사용량 합계는 input 9,429, output 227, reasoning 167, cache-read 25,856이었다. 모델은 `tokensaver_docs_context`로 원문 근거를 받은 뒤 `tokensaver_docs_read`를 다시 호출해 같은 7행을 중복 전달했다. 답변은 맞았으나 해당 전역 plugin 실행은 토큰 절감 경로로 실패했고, 실제 청구액은 무료 endpoint라 기록되지 않았다.
- 별도의 전역 main 실행에서 OpenCode 내장 `read`가 같은 원문 근거를 재전달한 것도 관측했다. 이 실행 역시 작업 branch 소스 검증이 아니다. 코드 검사상 branch의 기존 guard는 `context`가 아직 실행되지 않았거나 `no_match`인 경우에만 내장 read를 막았고, status가 `ready`이면 중복 read도 허용했다.
- `plugins/opencode/index.js`에서 context 결과의 excerpt/next 파일과 허용된 이어 읽기 위치를 세션 상태에 저장한다. 완전한 근거가 이미 반환된 파일은 native `read`/`grep`과 `tokensaver_docs_read` 모두 다시 열지 못하게 하고, 전체 요약처럼 `next`가 있는 경우에는 정확히 그 파일·시작 위치의 bounded read 1회만 허용한다. 다른 문서 파일은 해당 상태로 오차단하지 않는다.
- `tests/test_model_plugin.py::test_v2_complete_context_evidence_blocks_redundant_markdown_read`는 짧은 문서 근거가 완전한 뒤 플러그인 read와 OpenCode 내장 read 양쪽이 차단되는지 검사한다. `test_v2_whole_document_summary_continues_from_bounded_next_line`는 지정된 다음 행 이후 재읽기는 차단되는지 검사한다. 두 테스트 모두 통과했다.
- 재시험: `openrouter/google/gemma-4-26b-a4b-it:free`는 공유 upstream 429로 답변 전 종료되어 증거에서 제외한다. 격리 config에서 SDK dependency를 연결하지 않은 초기 시도는 프로젝트 플러그인이 로드되지 않아 제외했다. 이후 `OPENCODE_CONFIG_DIR`로 전역 main을 비활성화하고 SDK dependency가 포함된 프로젝트 복사본만 로드해 수정 branch를 실제 OpenCode `2.4.3`에서 시험했다.
- OpenCode `--file policy.md`의 prompt hook 입력은 `files: []`이고 `prompt.text` 안에 `<file name="policy.md">…</file>` 형태로 원문이 들어오는 것을 임시 계측으로 확인했다. 질문 부분만 추출하고 원문 파일이 로컬 파일과 일치할 때 bounded TokenSaver 근거로 교체하는 코드는 이 실제 구조와 일치하며 기존 inline attachment source 테스트가 교체 경계를 검증한다. 임시 계측은 훅 진입 전 입력만 저장했으므로 최종 모델 HTTP request 전체 trace는 아니다.
- 수정 branch 실행에서 일반 질문은 14일 기한과 주문제작품 하자 예외를 정확히 답했고 줄 3·5를 인용했다. 모델이 변환 Markdown의 `read_document`를 다시 요청했지만 호스트 도구 훅이 명시적 전체 요약이 아닌 후속 읽기를 거부했다. 최종 run의 합계는 input **13,179**, output **329**, reasoning **139**, cache-read **15,104**였다. 이 값에는 호스트/플러그인 문맥이 포함되고 동일 조건 미설치 대조군이 없으므로 절감률이 아니다.
- 별도 수정 branch prompt에서는 사용자가 source 재검증을 명시했을 때도 read/grep/shell을 허용하도록 설정하고 단위 테스트로 확인했다. 이는 사용자가 직접 요청한 검증만을 위한 예외이며, 일반 문서 질문의 중복 읽기 제한을 해제하지 않는다. 이 예외의 실제 OpenCode UI 확인은 미실행이다.
- 실행된 검증: `./.venv/bin/python -m unittest discover -s tests -q` 전체 로컬 suite 376개 통과, 12개 환경 조건 skip. 최신 수정 후 source branch plugin과 source CLI shim을 한 임시 bundle에 구성해 `tests.test_opencode_plugin` 8개도 별도 실행했고 전부 통과했다. 관련 V2 회귀 테스트 5개도 통과했다. 단위 테스트에서 원본/변환본 경로 별칭, 내장/MCP/shell 중복 읽기 제한, 전체 요약의 다음 범위 이어 읽기, 사용자가 명시적으로 원문 검증을 요청한 경우의 예외를 확인했다. provider 429로 끝난 OpenCode 요청은 사용량/정확도 비교에 포함하지 않는다.
- 빌드 플러그인용 `tests.test_opencode_plugin`를 source 경로로 직접 실행한 초기 시도는 유효한 검증이 아니어서 제외했다. 이후 SDK와 source CLI shim을 포함한 임시 bundle fixture로 해당 8개 테스트를 모두 통과시켰다. 정식 native release bundle build 및 Windows 런타임은 별도 미검증이다.
- 수정된 최신 source를 전역 main과 분리한 실제 OpenCode 2.4.3 프로젝트에서 일반 사실 질문으로 실행했다. 모델은 첫 모델 입력에 앞서 evidence로 교체된 경로에서 답했고, 변환본 `tokensaver-docs_read_document` 추가 요청은 evidence가 충분하다는 guard 응답으로 차단됐다. 답은 정확했다. 한 번의 실행이며 동일 환경 미설치 대조군이 없어 절감률로 보고하지 않는다.
- 남은 다음 순서: (1) Codex U2 첫 응답 산술 오류와 citation 실패의 정확도 guard를 더 검증, (2) 두 호스트의 미설치 대조군/반복 및 OpenCode 1/3/10턴 대화 비용 측정, (3) 이미지 비전 모델 변경/저장 위치 UI 실기와 정식 native bundle/Windows runtime 검증이다. Codex A/C 10턴 1회 짝은 이미 실행했으나 조건별 3회 및 후속 라벨 수정 비용은 미측정이다. 유료 모델 사용 또는 계정 키 변경은 하지 않는다.

### 2026-12-01 — OpenCode 비교·전체 요약의 실제 호스트 후속 검증

- 두 견적 Markdown을 동시에 `--file`로 전달한 실제 OpenCode 2.4.3 실행에서 최초 구현은 파일당 max token 250을 설정해 양쪽 inline context가 `budget_exceeded`가 됐다. 모델이 `tokensaver_docs_context`를 두 번 호출했고 비교 답변은 맞았지만 자동 첫 입력 치환은 실패였다. 로컬 CLI 경계에서 동일 파일이 250일 때 실패하고 300일 때 ready가 되는 것을 확인했다.
- inline context 예산을 문서당 최소 350으로 올리고, 훅이 이미 bounded evidence를 프롬프트에 넣으면 그 근거를 직접 사용하도록 세션 지침을 추가했다. 두 문서 fixture가 각각 350 예산을 받고 상태가 모두 ready일 때 prompt를 교체하는 회귀 테스트를 추가했다.
- 수정 후 동일한 OpenCode 2.4.3 격리 프로젝트/모델로 재실행했다. 두 문서의 기본가·배송비·부가세 규칙이 첫 요청 문맥에 들어갔고, 모델 도구 호출 0회로 A KRW 113,300 / B KRW 110,000, B가 KRW 3,300 저렴하다는 답과 두 파일 줄 3–5 인용을 반환했다. 사용량은 input **726**, output **197**, reasoning **60**, cache-read **13,568**이었다. 합성 문서 1회 결과라 절감률/중앙값은 계산하지 않는다.
- 전체 요약은 7개 섹션·27행 합성 문서로 실행했다. 첫 시도에서는 `next.file`의 프로젝트 상대 경로가 플러그인 CLI 작업 디렉터리 기준으로 처리되어 이어 읽기가 ENOENT로 실패했다. 이후 context의 source/excerpt/next 경로를 세션 프로젝트 기준 절대 경로로 정규화하고, `read`는 실제 성공 후에만 continuation 사용 상태를 소비하도록 바꿨다. MCP `read_document`/`outline_document`에도 프로젝트 경로를 넘기고 이미 전달된 내용의 중복 outline은 거부한다.
- 최신 source plugin 격리 실행에서 전체 요약 모델은 `offset: 9`부터 마지막 줄 27까지 bounded read 1회만 했다. 이후 원문을 `wc -l`로 다시 열려는 shell 도구는 차단됐다. 답변에는 7개 섹션 모두, 14일 환불·7일 하자 신고·5영업일 환불 처리 기한, 배송비·주문제작·세일·묶음배송 예외와 줄 인용이 포함됐으며 사실 오류는 발견하지 못했다. 사용량은 input **875**, output **929**, reasoning **211**, cache-read **43,264**. 무료 제공자 및 단일 실행이며 대조군이 없어 비용절감 결과로 계산하지 않는다.
- 회귀 테스트는 파일당 최소 근거 예산, 첫 프롬프트 다중 첨부 치환, 상대 `next.file`의 프로젝트 기준 정규화, MCP continuation 경로 변환, 읽기 실패 후 재시도, 성공한 continuation 1회 제한, 비요약 중복 읽기 차단, 명시적 원문 재검증 예외를 다룬다. 전체 suite `./.venv/bin/python -m unittest discover -s tests -q`: **378 통과, 12 환경 skip**. 최신 source plugin + source CLI shim 임시 bundle의 `tests.test_opencode_plugin`: **8 통과**.
- 진행된 범위: 두 파일 비교와 전체 요약, U3 같은 세션 후속 질문, U5 새 대화 재검색을 OpenCode에서 실행했다. Codex에서도 U3/U5/U6 및 U2 비교/재검산을 실기했다. 남은 순서: OpenCode 동일 호스트 비용 대조/반복, Codex 비용 pilot 반복·후속 라벨 조건, U1~U6 빈틈, 이미지 모델 UI, native package/Windows 검증. 합성 Markdown 시험은 PDF·복잡 표·이미지 및 실제 사용자 문서 성능을 대표하지 않는다.

### 2026-12-01 — Codex hook 근거 우선 경로 실기 확인

- temporary test project에서 새 marketplace `codex-hook.sh`를 호출하고, 테스트용 cached-runtime shim을 통해 **현재 checkout의 `.venv` source CLI**로 전달했다. Codex CLI `0.172.0`, `gpt-6-luna`, `workspace-write`, 합성 `policy.md`를 사용했다. Codex는 `UserPromptSubmit` 이벤트에 `session_id`, `turn_id`, 문서 경로 질문을 전달했다.
- Codex 답변: 환불 기한 14일, 주문제작품은 하자일 때만 예외를 맞췄다. CLI JSON 이벤트에 `command_execution` 항목이 없었다. 즉 이 단일 실행에서는 훅이 파일을 보관하고 근거를 추가한 뒤 모델이 직접 `rg`/`nl`/CLI로 원문이나 archive를 다시 열지 않았다. 임시 project archive에는 원본 SHA-256과 일치하는 1개 변환 버전이 생성됐다.
- 토큰 사용량: input **23,257**, cached input 12,160, output **35**, reasoning 0. 이는 성공한 단일 호스트 관측값일 뿐이다. 앞선 skill-only run(55,308 input)은 `--ignore-user-config`, project-local skill 등 조건이 달라 같은 계열의 대조군으로 삼지 않는다. 절감률은 아직 계산하지 않는다.
- 이 실행은 Codex project hook과 source CLI launcher를 사용했다. Marketplace plugin manager에서 새 manifest를 설치하고 훅 신뢰를 누르는 실제 UI/cold-start 흐름은 아직 검증하지 않았다. 첨부목록이 없는 경로 없는 첫 첨부 질문도 미검증이다.
- 최신 회귀 재실행: `./.venv/bin/python -m unittest tests.test_knowledge tests.test_plugin_packages tests.test_marketplace_metadata -v` 48개 통과. `git diff --check`, hook JSON/manifest JSON parse, `sh -n` 통과. PowerShell은 이 환경에서 실행할 수 없어 Windows 검증은 남는다.

### 2026-12-01 — Codex U3 실기 및 U5 검색 차단 기록

- Codex CLI 0.172.0의 격리된 프로젝트 설정에 `UserPromptSubmit`/`PreToolUse`/`Stop` project hook을 등록하고, gpt-6-luna로 첫 질문과 `codex exec resume` 후속 질문을 같은 세션에서 실행했다. 첫 답은 14일 환불 기한을 `policy.md` 2행으로 인용했다. 이후 원본은 1회 archive/version/Markdown 변환됐고 세션 source pin에 버전·conversion 해시가 기록됐다.
- 같은 세션에서 파일명을 다시 말하지 않은 “What about custom-made products?” 질문은 3행 근거로 “하자인 경우만 환불”이라고 맞게 답했고 “발췌 밖 세부 조건은 확인하지 못했다”고 한계를 밝혀냈다. 첫 턴 usage input 22,858/cached 7,296/output 84/reasoning 0, 후속 input 46,471/cached 14,592/output 181/reasoning 0. 후속 입력이 더 컸지만 이 수치는 두 턴의 서로 다른 전체 세션 입력이며 fixed Codex context·대화 이력·hook evidence 비용을 분리하지 않았다. U3 기능·정확도는 단일 실행 부분 통과, 비용 효과는 미측정이다. 실행은 격리 실험용 `--dangerously-bypass-hook-trust`를 사용했고 Marketplace 설치/사용자 신뢰 UI 시험은 아니다.
- Codex U5 합성 report/source를 새 임시 프로젝트 archive에 보관·변환한 뒤, 새 Codex 대화에서 `knowledge search` CLI fallback으로 검색해 답을 완료했다. read-only sandbox에서는 CLI가 임시 디렉터리를 만들지 못해 실패했지만, 격리된 같은 fixture를 `workspace-write`로 실행하자 검색이 성공했고 “도착 시 하자, 7일 안 사진과 함께 신고”라는 정답 및 archive line citation을 반환했다. 다른 파일 read는 0회였다. 이 성공 실행은 단일 실기이며 대조군·반복이 없어 절감 미측정이다.
- U5의 read-only failure는 환경 실패로 별도 기록한다. 제품의 좁은 작업 범위에서 hook이 local archive search를 수행하고 Markdown 결과를 주입하는 흐름은 확인됐다. Marketplace plugin manager UI 및 사용자가 실제 승인하는 trust 화면은 미검증이다.
- Codex U6 편집 대조: 임시 프로젝트의 `README.md`에 `recieve`를 `receive`로만 고치라고 gpt-6-luna/Codex CLI에 요청했다. 결과 파일은 정확히 수정됐고 TokenSaver source hook은 해당 파일을 archive하지 않았다 (store에는 초기 `config.json`/`index.md`만 있고 raw version 없음). 모델은 기본 `rg`/Python 편집만 호출했다. 사용량 input **87,844**, cached input **67,584**, output **378**, reasoning **24**로 고정 호스트 문맥이 매우 컸다. 이는 작은 편집 단일 사례이며, plugin marketplace 설치 실기는 아니고 무설치 대조도 없으므로 절감률로 계산하지 않는다.

### 2026-12-01 — Codex 토큰 비용 10턴 짝 pilot 및 citation/arithmetic 수정

- Codex CLI 0.172.0, `gpt-6-luna`, 동일한 10개 user turn, 동일 16행 합성 `report.md`, 새 프로젝트 세션을 사용해 A(프로젝트 hook 없음)와 C(project hook/evidence)를 각 1회 실행했다. 모델/권한/호스트 설정은 같았고 Codex plugin hooks는 검증을 위해 invocation 동안 trust 검사를 우회했다. 이 시험은 Marketplace plugin manager 설치가 아니다.
- A는 input 1,548,374 (cached 하위분류 1,168,256), output 4,803. C는 input 1,333,684 (cached 977,024), output 1,749. C-A input −214,690 (−13.87%). 응답별 input도 첫 턴 43,753→22,182, 열 번째 274,684→252,814였다. cache는 총 input 안에 포함되며 따로 더하지 않았다. 단일 짝이라 중앙값/범위가 아니고 통계적 성과로 보지 않는다.
- 두 조건 모두 합성 정책 사실 10개는 답했으며 A는 첫 질문/재질문에서 `rg`를 2번 실행했다. C는 10턴 동안 shell/command execution 0회였다. 그러나 C의 초기 답변은 여러 citation을 source보다 한 행 뒤로 인용했다. 그 결과 품질 기준 실패로 처리하고, 근거 excerpt에 정확한 `[L<n>]` 태그를 각 Markdown 행에 붙여 해당 태그를 그대로 인용하도록 수정했다. 실제 Codex 새 첫 질문 재시험은 `[L4]`를 정확히 인용했다 (input 22,169/output 27).
- Codex U2 합성 견적 비교 첫 응답도 양쪽 가격 규칙과 citation은 확보했지만 계산 오류를 냈다: 실제 A 113,300원, B 110,000원이지만 모델은 A가 8,700원 싸다고 잘못 판정했다. 이를 품질 실패로 기록했다. 비교/합계 질문에만 각 source의 총액을 독립적으로 계산하고, 포함된 세금은 더하지 말고, 차액을 재검산하라는 조건부 hook 지침과 테스트를 추가했다. 같은 대화의 명시적 재검산 요청에서 A 113,300원, B 110,000원, B가 3,300원 저렴하다고 정확히 답하고 라벨 인용도 맞았다 (follow-up input 44,906/cached 21,888/output 300). 첫 답변은 여전히 실패이므로 이는 수정 후 재질문 성공이지 자동 U2 첫 응답 통과가 아니다.
- 지침 추가 후 다른 새 Codex session에서 같은 U2 첫 질문을 다시 실행했다. 이번에는 별도 재질문 없이 A=113,300원, B=110,000원, B가 3,300원 저렴하다고 답하고 양쪽 근거의 `[L2]`–`[L4]` 인용도 맞았다. usage input 22,111/cached 12,160/output 140. 이는 수정 후 한 번의 정확한 첫 응답이며 3회 반복 없이 안정성 완료로 보지 않는다.
- C 10턴 비용은 `[L<n>]` 라벨 및 conditional arithmetic 지침 추가 전 기록이며, 라벨을 포함한 정확한 절감율은 미측정이다. A/C는 각 1회라 조건별 최소 3 독립 세션 기준을 충족하지 않는다. 10-turn pilot의 비용 자체가 1.3–1.5M input tokens여서 계획된 3회 반복은 실행하지 않았다. 답변 품질 실패와 큰 사용량 때문에 이 한 쌍만으로 출시/절감 통과를 주지 않고, 반복은 더 저렴한 승인된 측정 환경이 준비되기 전에는 보류한다.
- 줄 라벨 및 arithmetic guidance 회귀: 첫 질문, 두 문서 비교, same-session 후속 인용, 조건부 계산 지침을 위한 `tests.test_knowledge` 대상 테스트 통과. 전체 suite는 이어서 재실행했다.
- 최종 해당 수정 회귀: `./.venv/bin/python -m unittest discover -s tests -q` **380 통과, 12 환경 skip**. `node --check plugins/opencode/index.js`, OpenCode/Python research-routing JSON 파싱, `git diff --check`도 통과했다.

### 2026-12-01 — OpenCode 시험 하네스 정정 및 최신 clean A/C 재시험

#### 오염된 OpenCode 표본 폐기

- 10턴 A/C 초안, 후속 citation smoke test, 중간 재실행은 `python3 - <<'PY'` heredoc 안에서 `subprocess.run(opencode...)`을 실행했고 OpenCode subprocess의 stdin을 닫지 않았다. `session export`에서 첫 사용자 메시지 뒤에 시험용 Python 하네스 전체가 붙어 있는 것을 확인했다. 이 실행들은 질문 문맥 자체가 달라진 표본이므로 토큰 수, 정답률, 도구 호출 횟수와 그 해석을 비교 근거에서 제외한다.
- 폐기된 실행에는 이전 문서에서 보고한 OpenCode 10턴 A/C 입력 합계 22,626/58,197, 인용 재시험 D/E/F/G, 그리고 그 실행에서 파생한 “오염 없는 10턴” 및 citation 통과 주장이 포함된다. 이전의 253,880→171,079 장문 결과는 별도 시점/경로 기록으로 남겨 두되 이 최신 시험과 합치거나 일반 절감률로 쓰지 않는다.

#### 유효한 3턴 A/C 짝

- OpenCode CLI 2.4.3, 동일 모델 `openrouter/nvidia/nemotron-3.5-lightning:free`, 16행 합성 `report.md`, 같은 세 질문, 각각 새 프로젝트/세션 1개를 사용했다. A는 격리 설정의 미연결 환경(H), C는 현재 수정 브랜치 플러그인 환경(J)이다. 서버별 설정 확인으로 플러그인 유무를 확인했다.
- 실행 드라이버는 외부 `.py` 파일에서 호출하고 각 `opencode run` subprocess에 `stdin=subprocess.DEVNULL`을 지정했다. session export에서 H/J의 사용자 메시지를 모두 확인해 프롬프트가 질문과 첨부 문서만 포함하고 실행용 하네스 문구는 포함하지 않음을 확인했다. session ID는 A `ses_dcf2ca523ffe9JmJGlBpdPpRlK`, C `ses_dcf27d11fffe42jmZ3w3niTSEz`다.

| 3턴 합계 | A 미연결 | C 현재 플러그인 | C-A |
|---|---:|---:|---:|
| 입력 토큰(`input`) | 17,159 | 20,270 | +3,111 (+18.1%) |
| 캐시 읽기(`cache.read`) | 25,344 | 29,568 | +4,224 (+16.7%) |
| 출력 토큰 | 198 | 411 | +213 (+107.6%) |
| `input + cache.read` 물량 합 | 42,503 | 49,838 | +7,335 (+17.3%) |

- `input + cache.read`는 토큰 물량 합이며 endpoint 가격을 반영한 비용이 아니다. 이 free endpoint에서는 청구 비용을 얻지 못했다. 표는 조건당 세션 1개라 반복 중앙값/범위가 아니다.
- 두 조건 모두 세 답변과 숫자 줄 인용이 맞았다: 표준 기한 4행, 주문제작 예외 7행, 승인 환불 기간 16행. A는 첫 턴 native `read` 1회 뒤 후속 두 질문에서 0회였다. C는 세 질문 모두 모델 tool call 0회였다.
- C의 user-prompt export에 들어간 evidence는 질문마다 각각 원문 `[L3]`–`[L5]`, `[L6]`–`[L8]`, `[L15]`–`[L16]`이었다. 짧은 16행 문서 전문을 세 번 넣지 않고 질문에 맞는 구간만 전달했다. 그래도 C의 input과 cache-read 합은 A보다 17.3% 높았다. 답변 품질과 자동화 경로는 이 파일럿에서 통과했지만 토큰 절감 기준은 실패다. 어느 정도가 플러그인의 고정 도구/설명, host prompt, cache, evidence 때문인지는 분리 측정하지 않았다.

#### 최신 압축 코드 재시험

- H와 같은 A 기준 세션에 대해, 현재 압축 변경을 반영한 별도 프로젝트 K에서 동일한 모델·문서·3개 질문을 실행했다. 외부 Python 드라이버와 `stdin=DEVNULL`을 사용했고 session export에서 하네스 문구가 없음을 재확인했다. A는 `ses_dcf2ca523ffe9JmJGlBpdPpRlK`, 최신 C/K는 `ses_dcf1dd959ffeDgqYOuTzKX3AFf`다.

| 3턴 합계 | A 미연결 H | C 압축 코드 K | C-A |
|---|---:|---:|---:|
| 입력 토큰(`input`) | 17,159 | 18,555 | +1,396 (+8.1%) |
| 캐시 읽기(`cache.read`) | 25,344 | 29,568 | +4,224 (+16.7%) |
| 출력 토큰 | 198 | 108 | -90 (-45.5%) |
| `input + cache.read` 물량 합 | 42,503 | 48,123 | +5,620 (+13.2%) |

- K의 user-prompt export에서 세 질문에 전달된 텍스트 길이는 281/388/449자였고, 모두 `[L4]`, `[L7]`, `[L16]` 근거를 포함했다. 하네스 본문은 없었다. 세 질문 모두 모델 tool call 없이 정답과 정확한 행 인용을 냈다.
- 압축 전 C/J보다 K의 `input + cache.read`는 1,715토큰 낮아졌지만, 동일 A/H 기준으로는 여전히 13.2% 높다. 이 단일 비교는 개선 신호이지 절감 통과가 아니다. `input + cache.read`는 청구 비용이 아니라 토큰 물량 대용치이며, 조건당 세션 1개라 변동성을 알 수 없다.
- 세션별 model request의 input 토큰은 A/H에서 `10,131 → 2,069 → 2,090 → 2,178`(첫 질문 중 native read tool round-trip 포함), C/K에서 `15,739 → 1,067 → 1,224`였다. C는 native read 왕복이 없어 후속 요청은 더 작았지만, 첫 model request가 A의 첫 요청보다 5,608토큰 컸다. 요청 순서와 도구 구성이 다르므로 이 차이를 플러그인 도구 스키마만의 비용으로 단정할 수는 없다. 다만 고정 skill/system/tool manifest가 문서 근거보다 큰 비용 후보라는 가설을 세울 근거가 생겼다. 비문서 대화의 plugin-on/off 대조가 아직 없어 idle overhead와 문서 처리 overhead를 나눠야 한다.

#### 이번 수정과 회귀

- `plugins/opencode/index.js`의 document context는 집중 질문의 기본 예산을 300토큰으로 낮추고 전체 요약 기본 예산은 1,000으로 둔다. 같은 synthetic 문서에서 300 예산 CLI 결과는 질문별 3행 안팎만 반환했고, 500 예산은 16행 전체를 반환했다.
- 모든 context excerpt 행에 원문 절대 줄 번호 `[L<n>]`를 붙여 모델이 헤딩/발췌 순서로 다시 세지 않도록 했다. 파일명 없는 일반 질문형 후속(예: “How long…?”, “What date…?”)도 직전 문서 source에서 질문별 context를 받는다. 검색 결과가 없으면 문서 evidence를 넣지 않고 이전 문서 상태를 지운다.
- 자동 테스트 `test_v2_same_session_follow_up_reuses_source_without_replaying_original`은 후속 evidence가 제한 주입되고 반복 `tokensaver_docs_read`가 막히며 관련 없는 날씨 질문에서 문서 안내가 사라지는 것을 확인한다. 다중 문서 요약 예산도 새 500 기본값을 반영했다.
- 인용 지시는 실제로 `<project-relative source filename> [L<n>]`를 명시하도록 바꿨다. 모델 출력은 이 재시험에서 `[L<n>]`는 붙였으나 파일명은 출력하지 않아, 인용 표기 요구는 부분 통과로 기록한다.
- 압축 serialization 및 후속 질문 변경 뒤 전체 회귀 `./.venv/bin/python -m unittest discover -s tests -q`에서 **380 통과, 12 환경 조건 skip**. 테스트의 citation-string assertion을 `includes` 확인으로 정리한 다음 관련 두 테스트도 통과했다. `node --check plugins/opencode/index.js`, `git diff --check` 통과.

#### 남은 순서

1. 같은 호스트·모델에서 비문서 1턴 A/C를 비교해 plugin idle overhead를 먼저 잰다. 그 뒤 host/tool schema/이력/evidence를 나눌 수 있는 trace를 수집하고, 원인을 확인하기 전에는 특정 구성요소를 단정하거나 임의로 도구 기능을 제거하지 않는다.
2. 원인 확인 후에도 정확도와 사용 흐름을 유지하면서 C의 3턴 누적 물량을 A 이하로 줄이는 변경을 설계한다.
3. 수정된 현재 코드와 깨끗한 stdin 하네스로 A/C를 조건별 최소 3회 반복한 뒤에만 중앙값·범위와 출시 판단을 낸다.
4. Codex A/C 10턴 표는 저장소 안에 raw session export가 없어 prompt provenance를 다시 확인해야 한다. OpenCode 발견을 Codex에 그대로 일반화하지 않되, 재시험은 반드시 user prompt export로 하네스 오염 여부를 확인한다.
5. 실제 Codex marketplace 설치/신뢰, 첨부만 한 질문, reader 합산 비용, 이미지 모델 선택 UI, Claude Code, Windows/native package 검증을 완료한다. 전체 출시 판정은 `[ ]` 보류다.

### 2026-12-01 — OpenCode U3 후속 질문 및 U5 새 대화 조사 검색 실기

- U3: 격리된 OpenCode 2.4.3 서버에서 `policy.md` 첫 질문으로 환불기한을 확인한 뒤 같은 session ID에서 파일명 없이 주문제작품 예외를 물었다. 두 번째 답변은 “하자인 경우만 환불”을 `policy.md` 1–6행 인용으로 답했고 모델 도구 호출은 0회였다. 첫 턴 usage input 16,035/output 80/reasoning 179, 두 번째 턴 input 16,239/output 116/reasoning 227 (cache 0)이었다. 답은 맞지만 호스트/대화 문맥 입력이 매우 크고 미설치 대조군이 없으므로 토큰 절감 통과로 계산하지 않는다.
- U5 첫 실행: 별도 새 대화에서 조사 archive를 검색하자 모델은 `custom-made exception`만 검색해 이전 시험용 환불 정책 문서 2개와 조사보고서를 함께 받았다. 답에는 7일 내 도착 하자 신고라는 정답이 포함됐지만, 존재하지 않는 `tokensaver_docs_read_document`를 호출했다. 해당 도구는 실행 전 거부됐으나 이후 응답에 서로 다른 문서의 인용이 섞였다. 답변만 부분 통과하고 도구 선택·검색 정밀도 기준은 실패로 기록한다.
- 이를 반영해 `plugins/opencode/research-routing.json`과 `tokensaver_docs/data/research-routing.json`, OpenCode native search tool 설명을 강화했다. 조사 주제/보고서명과 질문 용어를 함께 검색하고, 근거가 충분하면 바로 답하도록 했다. 잘린 근거를 이어 읽어야 할 때만 `sources[next.source_index]`와 `next.start_line`을 해석해 실제 등록된 `tokensaver_docs_read`로 정확히 한 번 이어 읽도록 했다. 없는 도구명과 원문 재열기는 금지한다.
- 안내만으로 충분하지 않은 것이 첫 실행에서 드러나 실행 훅도 강화했다. 새 대화 archive follow-up 검색은 최대 2회로 제한하고, 검색 결과를 받은 뒤 내장 파일 읽기/outline/search와 shell 기반 Markdown 읽기를 차단한다. `truncated=true`인 경우에만 반환된 정확한 파일·행의 bounded continuation을 1회 허용한다. 잘못된 경로·행, 반복 읽기, 검색 재시도 한도 초과는 실행 전 거부한다.
- 회귀: research guidance에서 도구 이름에 접두사가 중복되던 치환 버그도 고쳤다. `test_v2_research_routes_natural_prompts_and_skips_unnecessary_sync`, `test_v2_research_capture_and_fresh_chat_search_use_archive_tools`, 신규 `test_v2_research_followup_blocks_redundant_reads_and_bounds_truncated_continuation` 3개 통과했다.
- U5 재실행: 새 OpenCode 세션은 주제/질문형 검색어 `refund policy custom exception`으로 한 번 검색했다. 결과에는 의도한 `refund-policy.md`와 유사 과거 시험 문서 2개가 함께 있어 검색 정밀도는 개선 대상이나, 모델은 report 발췌와 archive 요약을 이용해 “도착 시 하자, 7일 안 신고”를 정확히 답했다. 추가 검색·read·shell 호출은 0회였다. usage input 1,961/output 178/reasoning 1,389/cache-read 14,784. 합성 자료 1회이며 미설치 대조군이 없어 절감은 미측정이다.
- 판정: OpenCode U3/U5 실제 호스트 흐름의 정확성과 무재독 경로는 부분 검증됐다. 첫 시험에서 발견한 잘못된 도구 호출과 반복 읽기를 실행 가드로 닫고 재시험에서 archive 검색 1회로 답했다. Codex U3/U5도 실제 CLI에서 한 번씩 통과했으나 반복/대조 비용은 미측정이다.

### 2026-12-01 — OpenCode U6 일반 Markdown 편집 실기

- OpenCode CLI 2.4.3 격리 프로젝트에서 합성 `editing.md`를 첨부하고 `recieve`를 `receive`로만 고치라고 요청했다. 모델은 파일을 읽고 `edit` 도구로 한 문장만 바꾼 뒤 결과를 확인했다. 파일의 다른 줄은 유지됐다.
- 실행 기록에 TokenSaver context/search/prepare/capture 도구 호출은 0회였다. 모델은 기본 파일 읽기/편집/확인만 사용했다. usage는 input 861→1,216→1,370→1,555, output 75→107→75→27, reasoning 183→24→14→26, 각 단계 cache-read 14,784였다. 호스트 문맥이 포함된 단일 실행이며 무설치 대조군이 없어 절감 비교로 쓰지 않는다.
- 이는 명시적인 오타 수정 U6 한 건만 확인한다. Codex, 더 복잡한 기존 문서 편집, 수정 요청에서 보관된 문서를 잘못 검색하는지에 대한 반복 시험은 남는다.
- 전체 회귀: `./.venv/bin/python -m unittest discover -s tests -q` **380 통과, 12 환경 skip**. 실행 후 `node --check plugins/opencode/index.js`, 두 research-routing JSON 파싱 및 `git diff --check`도 순차 확인했다.

### 2026-12-01 — OpenCode 검색 주제 좁히기 및 이미지 save-path 실기

- U5 검색의 첫 topic-filter 재시험은 모델이 파일명 그대로 `refund-policy`를 검색했을 때 키워드 토큰화가 하이픈을 포함한 단일 단어로 처리해 `no_match`가 나는 것을 드러냈다. `tokensaver_docs/context.py`에서 검색어 단어를 하이픈 기준으로 분리하고, 프로젝트 archive search가 보고서 파일명과 검색어의 두 단어 이상 일치 시 제목이 일치하는 문서만 컨텍스트 대상으로 삼도록 보완했다.
- 동일 OpenCode 2.4.3 격리 서버·새 대화에서 현재 plugin과 CLI source로 재시험했다. 모델은 `refund policy custom-made exception`으로 한 번 검색했고 결과는 의도한 `refund-policy.md` 1개뿐이었다. “도착 시 하자, 7일 안 신고”를 올바르게 답했다. 모델이 뒤이어 MCP `read_document`를 추가 호출했지만, 근거가 충분해 plugin guard가 실행 전에 차단했다. 따라서 실제 추가 원문 읽기는 0회이고, 시도된 도구 호출은 1회다. usage: 검색 전 input 1,021/output 105/reasoning 746/cache-read 14,784; 차단 도구 호출 후 input 1,874/output 110/reasoning 274/cache-read 14,784; 최종 응답 input 197/output 133/reasoning 167/cache-read 16,896. 검색결과 정밀도와 정확도는 통과, 모델이 중복 도구를 시도한 점 및 단일 run/대조군 부재로 절감 판정은 보류한다.
- 신규 테스트 `test_research_search_prefers_documents_matching_a_specific_topic_title`은 report topic과 제목이 일치하는 파일만 남기는 동작과 하이픈 slug 검색을 확인한다. `test_v2_research_followup_blocks_redundant_reads_and_bounds_truncated_continuation`은 `saved refund-policy research` 영어 표현을 후속 조사로 인식하고, 검색 전 디렉터리 열기/셸 검색을 차단하며, 검색 뒤 정확한 bounded continuation 외 읽기를 막는 경로를 확인한다.
- 이미지 경로: 임시 HTML에 파란 PNG를 넣고 실제 CLI `prepare --image-mode save-path`로 변환했다. 결과 `ready`, `ai_calls=0`; `out/assets/`에 이미지 1개가 원본과 바이트 단위로 동일하게 저장됐고 Markdown에는 `[이미지]` 및 상대 자산 경로가 본문 문단 사이에 기록됐다. 이는 모델 선택 없이 이미지를 보존하는 경로의 종단 CLI 확인이다. 실제 OpenCode/Codex 질문 UI에서 이미지 비호환 모델에 대해 “모델 변경 / 위치만 저장” 선택을 보여주는 흐름과 변경 모델 품질은 별도 미검증이다.
- 남은 순서: OpenCode/Codex U1~U6 반복 및 미설치 대조, Codex U2 정확성 지침 이후 새 세션 첫 답변 확인, Codex/A~C 비용 3회 중앙값, OpenCode 1/3/10턴 비용, 이미지 모델 UI, native package/Windows runtime 검증이다. 전체 출시 판정은 여전히 보류한다.

### 2026-12-02 — OpenCode 플러그인 전용 동작 및 자동 MCP 등록 제거

#### 사용자 요구와 원인

- 사용자는 TokenSaver를 OpenCode에서 **MCP 설정 없이 플러그인으로만** 사용하기를 원한다. OpenCode 설치 설정에는 TokenSaver plugin 패키지가 등록되어 있었고 별도의 사용자 MCP 설정은 없었다. 그런데 기존 플러그인 `plugins/opencode/index.js`는 검증된 CLI runtime이 로컬 캐시에 있으면 `ctx.mcp.transform(...)`을 호출해 내부 `tokensaver-docs` MCP 서버를 자동 등록했다. 따라서 사용자가 MCP를 끈 상태여도 플러그인이 별도 MCP 연결/도구 발견 경로를 띄울 수 있었다. 이는 사용자가 MCP를 설정한 결과가 아니라 플러그인 코드의 숨은 자동 동작이었다.
- OpenCode 로그에서 `server-discover-probe-1`의 `unknown message ID`/`Invalid request parameters` 경고 뒤 내부 MCP의 `connected tools=11`이 관측됐다. 플러그인 로드 시 이 MCP handshake가 프로젝트 시작 지연에 관여할 수 있다는 직접 증거다. 첫 원인 분석 시 전역 설치본은 v0.5.7이었으며, 현재 checkout 소스/마켓플레이스 문서는 v0.5.8을 가리킨다. 기존 전역 설치본은 이 checkout 수정만으로 바뀌지 않는다.

#### 수정 내용

- `[x]` OpenCode v2 플러그인의 `ctx.mcp.transform` 내부 서버 등록을 제거했다. 캐시된 runtime 유무와 관계없이 OpenCode 플러그인은 native plugin tools와 hooks만 등록·사용한다. MCP server discovery를 기다리거나 중복 도구 집합을 띄우지 않는다.
- `[x]` 문서화된 OpenCode native tool 경로는 그대로 두고, MCP 전용 tool alias/guard 경로를 정리했다. 단독 CLI와 별도 MCP adapter 지원은 이 플러그인 내부 서버 자동 실행과 별개의 제품 경로다.
- `[x]` `plugins/opencode/README.md`, `docs/marketplace.md`, `tests/test_marketplace_metadata.py`, `tests/test_model_plugin.py`를 plugin-only 계약에 맞췄다. 활성화 시 MCP 등록이 없는지와 runtime 없이도 native plugin tool 경로가 동작하는지 회귀 테스트에 고정했다.
- `[x]` 남아 있던 “background MCP connection이 준비되기 전에 도구 등록” 주석을 native plugin tool 등록을 설명하도록 수정했다.

#### 속도 및 응답 측정

- 격리한 OpenCode CLI와 동일한 무료 OpenRouter `nvidia/nemotron-3.5-lightning:free` provider로 간단한 `hi`를 비교했다. 미연결 기준 1.86/1.79/1.91초(입력 9,911), 기존 설치 플러그인 v0.5.7의 내부 MCP 경로 6.85/7.24/7.20초(입력 12,359)였다. 이 표본에서는 MCP 내부 등록 경로의 중앙 응답 시간이 약 7.20초, 미연결 기준 약 1.86초였고 입력도 2,448토큰 많았다.
- 같은 v0.5.7 플러그인 사본에서 내부 MCP 등록만 끈 시험은 1.61/26.76/1.60초였으며 세 응답 모두 정상 완료됐다. 두 정상 응답의 중앙값은 1.61초다. 26.76초 지연은 MCP가 없어도 발생했으므로 외부 provider/network 변동도 남은 지연 요인이다. 이 짝은 소수의 단일 호스트 시험이지 전체 사용자 환경의 원인 분해나 통계적 보증은 아니다.
- 수정된 현재 v0.5.8 소스를 fake cached runtime 경로로 띄운 `hi` 시험은 2.09초에 정상 응답했다. 실제 provider에 연결한 통제 시험에서 “응답 없음” 현상 자체를 재현하지는 못했다. 따라서 응답 불가의 모든 사례가 MCP 때문이라고 결론내리지 않는다. 다만 자동 MCP handshake와 그에 수반된 시작 지연은 코드/로그에서 확인했고 제거했다.
- plugin-only 경로도 native tool 설명을 호스트에 노출하므로 미연결 기준보다 입력 토큰이 증가할 수 있다. 이번 시험에서 관측된 +2,448 입력은 native 도구 schema/host prompt 등 구성요소별로 분해하지 못했다. MCP 제거는 이 고정 비용이나 provider 지연까지 제거했다는 뜻이 아니다.

#### 검증 및 현재 상태

- `[x]` 대상 테스트 4개 통과: marketplace 활성화 시 runtime bootstrap 금지, plugin native tool 목록, 소스에서 `ctx.mcp` 등록 부재, MCP context 없는 native tool 실행.
- `[x]` 전체 회귀 `./.venv/bin/python -m unittest discover -s tests -q`: **379 통과, 12 환경 조건 skip** (2026-12-02).
- `[x]` `node --check plugins/opencode/index.js`, `git diff --check` 통과. OpenCode 소스에는 더 이상 `ctx.mcp` 호출이 없다.
- `[x]` 코드와 문서는 commit `328753b` / PR #10으로 main에 병합됐고, Windows 전용 POSIX test skip 수정은 commit `9870f1c` / PR #11로 후속 병합됐다. 사용자는 OpenCode 플러그인을 재설치했다고 확인했다. 기존 v0.5.7 cache 관찰은 수정 전 기준선이다.
- `[~]` 사용자의 재설치 완료는 사용자 확인으로 기록한다. Orca OpenCode pane에서 실제로 새 패키지가 로드됐는지, 로그에 내부 MCP discovery/`connected tools=11`이 없어졌는지, `hi`와 첫 문서 질문이 응답하는지는 아직 세션 증거나 로그를 받지 않아 미검증이다.
- `[ ]` 같은 model/provider, OpenCode 버전, plugin/tool schema로 plugin off/on 각 3회 이상 반복해 p50/range와 input/cache/output usage를 기록한다. 비문서 `hi`에서 나타난 native tool 고정 토큰 비용도 별도 표기한다. 첫 문서 및 후속 문서 질문은 정확도와 저장/재사용을 함께 평가한다.

#### 당시 중간 판단 — PR #13 재검증으로 갱신됨

이 판단을 적을 당시에는 plugin-only 수정본의 native bundle 재검증이 끝나지 않았고, OpenCode integration fixture가 실패했다. 이후 fixture를 고친 PR #13에서 native bundle CI가 Windows·macOS arm64·macOS Intel 모두 통과했다(최신 재실행 run `46801277686`). 따라서 위의 “native bundle build는 통과하지 못했다”는 문장은 **당시 상태만을 설명하며 현재 상태가 아니다**. Orca 실기, 응답 지연의 완전한 원인 판정, 토큰 절감 효과는 여전히 미검증이고 출시 판정은 보류다.

### 2026-12-02 — main 병합·재설치 반영 및 남은 검증 갱신

#### 완료한 항목

- `[x]` OpenCode 내부 MCP 자동 등록 제거 및 plugin-only native tool 경로를 main에 병합했다: PR #10, merge commit `8d434a2df44b748b0d1500ea72d0367927ef9b90`.
- `[x]` Windows에서 POSIX 전용 `.sh` hook 검사를 돌려 실패하던 CI test를 Windows에서 skip하도록 수정해 main에 병합했다: PR #11, merge commit `9e79206f78ae38957a6f9b87cafee47608b8e992`.
- `[x]` 사용자는 OpenCode 플러그인을 새로 설치했다고 보고했다. 이는 설치 완료 사실이며 실제 런타임 동작 확인과 구분한다.
- `[x]` main tests workflow `46782346377`에서 Ubuntu·macOS·Windows × Python 3.11·3.13 여섯 조합이 통과했다. PR #13의 최신 head 재검증(run `46801277686`)에서도 Python matrix가 통과했다. 로컬 전체 suite는 379 passed, 12 skipped였다.

#### 발견된 문제와 상태

- `[x]` **OpenCode native bundle 재검증이 통과했다.** PR #12 native preview(run `46795865976`)에서 실패했던 두 OpenCode integration assertion을 PR #13에서 수정했다. 최초 재검증 `46799642816`과 PR #13 최신 head 재실행 `46801277686` 모두 Windows, macOS arm64, macOS Intel의 native executable smoke, first-run settings/model catalogue, plugin packaging, release archive, OpenCode preparation/read redirection 통합 검사 및 artifact upload를 통과했다.
- 두 원인을 현재 checkout에서 수정했다. MCP 테스트를 `test_v2_registers_native_tools_without_mcp_and_read_hook`로 바꾸고 MCP API가 제공돼도 등록 호출이 0회이며 native tools는 등록되는지 검사한다. 비교 fixture는 전체 문서 요약 표현을 제거해 focused compare 기준과 일치시켰다. 이전 검증에서 발견된 MCP alias 등록 기대 및 `[L<n>]` line-label 변환을 요구하지 않던 stale assertion도 native plugin 계약과 현재 context 결과에 맞게 갱신했다.
- 로컬 검증: built native executable 대신 임시 runtime-cache wrapper가 현재 checkout CLI를 호출하는 환경에서 OpenCode 전용 integration **8개 모두 통과**. 전체 `./.venv/bin/python -m unittest discover -s tests -q`도 **379 passed, 12 skipped**. 원격 세 플랫폼 native preview에서도 실제 PyInstaller executable 포함 검증과 OpenCode integration 검사가 통과했다.
- `[~]` PR #11의 native build workflow는 PR 병합이 완료되어 `refs/pull/11/merge`가 사라진 뒤 checkout을 시도해 시작 단계에서 실패했다. 이 실패는 빌드 코드 실패를 증명하지 않지만, PR #11 결과로 native build가 통과했다고 할 수도 없다.
- `[~]` Windows test suite의 기존 실패는 PR #11 후속 수정 뒤 최신 main 전체 matrix에서 통과했다. Windows 실제 Codex/PowerShell 설치 UI 및 OpenCode 사용성 검증은 별도로 남는다.
- `[~]` 사용자가 재설치했다는 사실은 확인됐으나 Orca 세션의 plugin load 로그와 답변 결과는 아직 없다. 새 패키지가 실제 로드됐는지, 일반 `hi`가 빠르게 응답하는지, 문서 질문에서 원본 보관/짧은 근거가 동작하는지, MCP 연결 로그가 사라졌는지를 확인해야 한다.
- `[x]` 수정된 plugin-only OpenCode native bundle CI에서 macOS arm64/Intel 및 Windows native build, 패키지 조립, 준비/읽기 리다이렉션, artifact upload까지 완료했다. 최초 통과 run `46799642816`, 최신 head 재검증 run `46801277686`.
- `[ ]` 연결/미연결 동일 조건의 `hi` 및 문서 질문을 각 3회 이상 비교한다. 응답 지연, 정상 종료율, 첫 답변 정확도와 input/cache/output token을 함께 기록한다. 기존 측정은 구형 내부 MCP 경로의 기준선이므로 새 plugin-only 버전의 성능 결과로 재사용하지 않는다.
- `[ ]` 토큰 절감 최종 게이트: OpenCode 1/3/10턴, Codex 후속 턴, 비문서 대화 overhead, Reader 합산 사용량을 같은 버전/모델/문서 조건으로 반복 측정하고 정답 품질을 함께 판정한다. 현재 전체 출시 판정은 `[ ]` 보류다.


### 2026-12-02 — Codex 비교기·OpenCode 공개 보고서 검증

- **PR #15 — Codex 비교기 입력 및 내부 일관성 검증 강화**: `scripts/compare_codex_conditions.py`에서 필수 token median의 bool/NaN/Infinity/음수 입력, 비표준 JSON 숫자, session별 totals와 turn usage 합계 불일치, aggregate/per-turn summary median 불일치 및 malformed usage record를 거부하도록 보강했다. 회귀 테스트를 추가했다.
- PR #15 초기 head `31ac8c0`의 CI에서 오류 검증 순서/테스트 기대 메시지 불일치가 발견되어 수정했다. 최신 head는 `a8ac32e80d6f5b487d26ba69b01fd8bb8dd0abea`다.
- PR #15 최신 Tests run [46815955343](https://github.com/winter0123/tokensaver-docs/actions/runs/46815955343) 및 [46815961066](https://github.com/winter0123/tokensaver-docs/actions/runs/46815961066)은 Ubuntu·macOS·Windows × Python 3.11·3.13의 6개 조합 모두 성공했다. Native bundle run [46815961166](https://github.com/winter0123/tokensaver-docs/actions/runs/46815961166)도 macOS ARM64, macOS Intel, Windows x64 세 플랫폼 모두 성공했다.
- **PR #16 — OpenCode 검증 보고서의 로컬 경로/입력 비노출**: `inspect_events` 결과에서 도구 입력 원문을 제거하고, 재현용 로컬 evidence와 공개 결과 보고서의 필드를 분리했다. 공개 보고서는 `model`, `version`, `exit_code`, `calls`, `passed` allowlist만 기록한다. 경로/입력 비노출 회귀 테스트를 추가했다.
- PR #16 최신 head `1bd4a3d9e41741e213a1897b3c57ea39cb13c48f`의 Tests run [46815172816](https://github.com/winter0123/tokensaver-docs/actions/runs/46815172816) 및 [46815158112](https://github.com/winter0123/tokensaver-docs/actions/runs/46815158112)은 6개 OS/Python 조합 모두 성공했다. Native bundle run [46815172914](https://github.com/winter0123/tokensaver-docs/actions/runs/46815172914)도 세 플랫폼 모두 성공했다.
- 두 PR의 자동화 테스트와 CI native bundle 검증은 통과했으나, 이 결과는 실제 사용자 PC 설치/호스트 로드, 실제 모델 request trace, Codex A~E 반복 실험, OpenCode/Orca 실사용 또는 토큰 절감 성과를 입증하지 않는다. 이 항목들은 기존 미완료 상태를 유지한다.
- PR #16은 검증 성공 후 2026-12-02 병합했다(merge commit `cb1f3628b96dd042cdf42744483720aef19fd4a9`). PR #15도 계획 문서 갱신을 포함한 최신 head의 6개 OS/Python 테스트 matrix가 통과한 뒤 2026-12-02 병합했다(merge commit `e68bf9a3f2b367155e1315a8b7f8dd426c9ff4c4`).


### 2026-12-03 — OpenCode 검증기 fail-closed 수정 병합

- PR #19 [fix: fail closed on unexpected OpenCode tool calls](https://github.com/winter0123/tokensaver-docs/pull/19)을 main에 squash 병합했다. merge commit은 `4e32cda739c193335570d9b89b60a9cea2007ed6`, 병합 전 검증 대상 head는 `76c54bffe54343f878fe14db5fe8b5859c749be1`이다.
- 기존 `scripts/verify_opencode.py`는 예상한 TokenSaver 준비 도구 외의 `tool_use` 이벤트를 무시할 수 있었다. 이 경우 예상한 준비 호출 2개가 있더라도 중간에 다른 MCP/호스트 도구가 실행된 사실을 놓치고 성공 판정할 수 있었다.
- 수정 후 허용 도구를 `tokensaver-docs_prepare_documents`, `tokensaver_docs_prepare` 두 종류로 제한했다. CLI/code fallback, 그 외 MCP/호스트 도구, malformed event/state, 잘못된 결과 JSON, bool·음수·비정수 `ai_calls`는 실패 처리한다. 회귀 테스트 4개를 추가했다.
- PR #19 최신 head의 Tests run [46996336665](https://github.com/winter0123/tokensaver-docs/actions/runs/46996336665) 및 Native bundle run [46996336802](https://github.com/winter0123/tokensaver-docs/actions/runs/46996336802)이 모두 성공한 뒤 병합했다. PR #18 병합 후 main matrix [46996296700](https://github.com/winter0123/tokensaver-docs/actions/runs/46996296700)도 6개 OS/Python 조합 모두 성공했다.
- PR #19 병합 후 main matrix run [47001816049](https://github.com/winter0123/tokensaver-docs/actions/runs/47001816049)은 Ubuntu·macOS·Windows × Python 3.11·3.13 여섯 조합 모두 성공했다.
- 이 변경은 검증기 자동화의 허위 성공 가능성을 줄인 코드 수준 개선이다. 실제 OpenCode/Orca 호스트에서 새 플러그인이 로드되는지, 실제 모델 실행의 tool event가 기대한 형태인지, 실제 토큰 절감이 발생하는지는 여전히 미측정이다.


### 2026-12-03 — Codex rollout 작업 수명주기 검증 강화

- PR #21 [fix: reject malformed Codex task lifecycle](https://github.com/winter0123/tokensaver-docs/pull/21)을 main에 squash 병합했다. merge commit은 `66d8dea918912d3dadc80c4e82cb418e9c434385`, 검증 대상 head는 `4dc663bd29103df122555a5f5b0339acf9c23175`이다.
- 중첩 `task_started` 및 고아 `task_complete` 이벤트를 host failure로 집계해 해당 세션이 비용 비교 표본으로 채택되지 않도록 수정했다. 각각의 회귀 테스트를 추가했다.
- PR #21 Tests run [47002042960](https://github.com/winter0123/tokensaver-docs/actions/runs/47002042960)의 Ubuntu·macOS·Windows × Python 3.11·3.13 여섯 조합과 Native bundle run [47002042976](https://github.com/winter0123/tokensaver-docs/actions/runs/47002042976)의 Windows·macOS ARM·macOS Intel 세 플랫폼이 모두 성공한 뒤 병합했다.
- 이 수정은 로그 무결성 및 비용 비교 표본 선별의 안전성을 높인다. 실제 Codex rollout 로그를 이용한 A~D 비용 실험이나 토큰 절감 실측을 대신하지 않는다.


### 2026-12-03 — PR #20 계획 문서 갱신 및 main CI 확인

- PR #20 [docs: record OpenCode verifier hardening merge](https://github.com/winter0123/tokensaver-docs/pull/20)을 main에 squash 병합했다. merge commit은 `df7926bbe67e37cb17f62dbb20808eaadf15a681`, 검증 대상 head는 `140dadb83362e63c0cb9b435b50ceba84cfedce4`이다.
- PR #20 Tests run [47004946910](https://github.com/winter0123/tokensaver-docs/actions/runs/47004946910)은 Ubuntu·macOS·Windows × Python 3.11·3.13 여섯 조합 모두 성공했다.
- PR #20 병합 후 main push run [47020644969](https://github.com/winter0123/tokensaver-docs/actions/runs/47020644969)도 여섯 조합 모두 성공했다. 이 run이 현재 `main` 기준의 사후 병합 CI 검증이다.
- 이 PR은 PR #19/#21의 수정 내용과 근거를 계획 문서에 반영한 문서 변경이다. 남은 실제 호스트 검증이나 반복 토큰 절감 측정을 완료한 것으로 간주하지 않는다.


### 2026-12-03 — PR #22 계획 문서 이력 및 main 사후 CI 기록

- PR #22 [docs: record PR20 merge and post-merge CI](https://github.com/winter0123/tokensaver-docs/pull/22)을 main에 squash 병합했다. merge commit은 `f2b08a81d92008d095c3dd23fb5aeb5a085652e6`, 검증 대상 head는 `a484c26f4b6e68d98b2e6e2a8df1873d9ccd7ad0`이다.
- PR #22 Tests run [47020938102](https://github.com/winter0123/tokensaver-docs/actions/runs/47020938102)은 Ubuntu·macOS·Windows × Python 3.11·3.13 여섯 조합 모두 성공했다.
- PR #22 병합 후 main push run [47021226253](https://github.com/winter0123/tokensaver-docs/actions/runs/47021226253)도 여섯 조합 모두 성공했다.
- 이 변경은 계획 문서의 최신 기준선과 검증 이력을 정합화한 문서 작업이다. Codex/OpenCode 실사용, 반복 A/B 비용 계측, 답변 정확도와 토큰 절감의 출시 기준은 여전히 미완료다.


### 2026-12-03 — PR #23 최신 기준선 갱신 및 main CI 확인

- PR #23 [docs: record PR22 merge and main CI](https://github.com/winter0123/tokensaver-docs/pull/23)을 main에 squash 병합했다. merge commit은 `ab2b0682a72659e964b7e451bd30bf79c89682ee`, 검증 대상 head는 `e9674a147d712cb58f84b48a55755ecdd5f2c8d8`이다.
- PR #23 Tests run [47021506410](https://github.com/winter0123/tokensaver-docs/actions/runs/47021506410)은 Ubuntu·macOS·Windows × Python 3.11·3.13 여섯 조합 모두 성공했다.
- PR #23 병합 후 main push run [47021875241](https://github.com/winter0123/tokensaver-docs/actions/runs/47021875241)도 여섯 조합 모두 성공했다. PR #23 병합 직후 main HEAD는 `ab2b0682a72659e964b7e451bd30bf79c89682ee`였다.
- 이 기록은 문서의 기준선과 CI 이력을 바로잡은 것이다. 실제 호스트 검증과 반복 비용 측정이 완료된 것은 아니다.


### 2026-12-03 — PR #24 계획 문서 기준선 및 main CI 확인

- PR #24 [docs: refresh plan baseline after PR23](https://github.com/winter0123/tokensaver-docs/pull/24)을 main에 squash 병합했다. merge commit은 `599ca0cdbb6e2a33457e5f08fc4fb7a0643ebc0f`이다.
- PR #24 병합 후 main push run [47023873077](https://github.com/winter0123/tokensaver-docs/actions/runs/47023873077)은 Ubuntu·macOS·Windows × Python 3.11·3.13 여섯 조합 모두 성공했다.
- PR #24는 PR #23의 병합 이력과 CI 결과를 계획 문서에 반영한 문서 전용 변경이다. 실제 호스트 검증 및 토큰 절감 실측 상태는 바뀌지 않는다.


### 2026-12-04 — 최신 main 변경 검토 및 첫 단계 검증

- 최신 main은 `f2d8ea9`(PR #31)이다. 코드 기준은 PR #23의 `ab2b068`; 그 뒤 PR #24/#25/#28/#30/#31은 계획 문서 이력 갱신이다. PR #19는 예상치 못한 OpenCode tool/MCP 실행을 fail-closed로 거부하고, PR #21은 중첩/고아 Codex task lifecycle을 비용 표본 부적격으로 처리한다.
- 최신 main을 임시 추출해 `tests.test_compare_codex_conditions`, `tests.test_opencode_verification`, `tests.test_codex_rollout`을 실행했다. **50개 테스트 모두 통과**했다. 저장소 테스트 파일은 실행으로 변경하지 않았다.
- A~D 실사용 비용 비교는 아직 완료되지 않았다. 저장소에는 대상 rollout JSONL이 없다. 로컬 Codex 기록에서는 `A-1` 10턴 1회(input 274,684)와 `C-1` 10턴 1회(input 252,814)를 추가 확인했다. 동일한 Codex CLI 0.172.0·gpt-6-luna였지만 두 세션 모두 분석기에서 TokenSaver evidence/skill 문자열이 0자로 집계됐고, 정확한 플러그인/훅 상태·프로세스 종료 코드·답변 citation 품질을 입증하지 못했다. 따라서 C의 단일 로그 input이 8.0% 낮았다는 산술만 기록하며, A/C 비용 비교나 절감 근거로 인정하지 않는다. 이 값은 기존 계획의 1.3–1.5M input 수치와도 달라 서로 다른 표본 또는 집계 경계일 수 있으므로 원출처 대조가 필요하다.
- 후속 분석에서 찾은 `C-1` 4턴 및 1턴 로그 각 1개는 계획된 10턴 표본이 아니므로 A~D 비교에 포함하지 않는다. 다음 순서는 조건을 식별할 수 있는 기존 로그/원출처를 대조하고, 확보되지 않으면 예상 input 규모와 품질 판정 방법을 먼저 명시한 작은 유효 pilot을 실행하는 것이다. 적격 반복 전까지 Codex 비용 원인과 절감 판정은 미완료다.


### 2026-12-04 — Codex 로그 재발견 및 로컬 OpenCode 응답 확인

- Codex CLI 0.173.0에서 최근 로컬 기록 18개를 원문 출력 없이 analyzer로 점검했다. 이 중 `A-1` 10턴 1개와 `C-1` 10턴 1개가 있었다. 두 표본은 Codex CLI 0.172.0·gpt-6-luna이며 input은 각각 274,684 / 252,814이다. C 표본은 A보다 8.0% 낮지만, 플러그인 evidence/skill 표식이 둘 다 0자이고 프로세스 종료 코드 및 답/citation 품질이 확인되지 않는다. 실행 조건과 자격이 확인될 때까지 참고 데이터로만 둔다. 계획서 앞부분의 기존 1.3–1.5M input 측정치와 표본/집계 경계가 달라 출처 대조가 필요하다. 원시 rollout은 로컬 밖으로 복사하지 않았다.
- Orca 1.4.286 runtime은 실행 중이며 접근 가능했지만 현재 작업공간의 Orca 탭과 터미널은 비어 있었다. 현재 활성 Orca plugin 목록에는 TokenSaver가 없었다. 이는 사용자 OpenCode 플러그인과 별개의 Orca 확장 목록이다. 사용자가 가리킨 기존 Orca/OpenCode 세션을 직접 검증하지 못했다.
- 로컬 OpenCode 2.4.4의 `opencode plugin list`에는 `orca-opencode-status-tui`만 있고 TokenSaver plugin이 없다. 기본 OpenRouter 모델로 `hi`를 보낸 결과는 1.36초 후 provider 402로 실패했다. 오류는 요청 최대 출력 64,000 토큰 대비 현재 허용량 5,965 토큰을 표시했다. 모델 본문 usage는 생성되지 않았다.
- 무플러그인 로컬 기준을 보기 위해 `opencode/big-pickle`로 한 번 실행했다. `hi`에 12.56초 후 응답했다(input 20,046 / output 27 / reasoning 121, cache read/write 0). 모델은 `glob` 도구를 1회 호출했다. 단일 실행이며 Orca의 사용자 설정·TokenSaver 활성 상태를 재현하지 않으므로 고정 overhead 비교나 출시 판정에 포함하지 않는다.
- 같은 OpenCode 2.4.4·`opencode/big-pickle`·`hi`를 빈 임시 디렉터리에서도 1회 실행했다. 3.79초 후 응답했고 input 9,441 / output 20 / reasoning 27 / cache 0, 도구 호출 0회였다. 프로젝트 안의 무플러그인 실행보다 input 10,605, 시간 8.77초가 더 컸다. 프로젝트 실행에서 `glob` 검색이 발생한 점과 연결된 차이로 보이지만, 단일 표본이고 provider/스케줄 지연도 통제되지 않아 인과관계는 미확정이다. 이 차이는 TokenSaver plugin 비용으로 귀속하지 않는다.
- 다음 조치: 로컬 기본 provider의 402 잔액 제약은 사용자가 provider 설정/크레딧을 직접 바꾸지 않는 한 해소할 수 없다. 이후 TokenSaver가 설치된 실제 Orca/OpenCode 세션에서 같은 모델 `hi`와 문서 질문을 수행하고, plugin-only/MCP 부재 및 usage를 기록한다. 사용자 세션이 열려 있지 않아 그 검증은 현재 미완료다.


### 2026-12-04 — Codex marketplace hook 실행 경로 수정

- Codex marketplace hook의 최종 실행문이 `scripts/run.sh`를 직접 실행하고 있었으나 패키지 내 launcher 파일 mode는 `100644`다. 따라서 Unix에서 marketplace hook이 문서 질문을 분류해도 launcher 실행이 `Permission denied`로 실패할 수 있었다. 앞서 수행한 synthetic A/C pilot에서 C가 TokenSaver evidence/archive를 만들지 못한 원인과 일치하지만, 해당 pilot 프로세스의 원시 stderr를 보존하지 않았으므로 원인 귀속은 코드 경로와 재현 테스트에 근거한 강한 추정으로 기록한다.
- `codex-hook.sh`가 `sh "$root/scripts/run.sh" knowledge hook`으로 실행하도록 바꿨다. 회귀 테스트 fixture의 `run.sh`는 실행 권한을 주지 않고도 hook을 통해 호출되는지 검사한다.
- 로컬 검증: `tests.test_plugin_packages.PluginPackagingTests.test_marketplace_codex_hook_skips_cold_unrelated_prompts_and_routes_documents` 통과, `sh -n marketplace-plugin/scripts/codex-hook.sh` 통과, `git diff --check` 통과.
- 이 수정은 checkout에 설치한 marketplace hook의 launcher 호출 결함을 고친 코드 수정이다. 기존 사용자 설치에 반영하려면 새 plugin 버전이 필요하다. Codex UI에서 실제 marketplace 설치·신뢰·첫 문서 질문을 실행하는 검증, 실제 archive/evidence 생성, A/C 반복 비용 비교는 아직 남아 있으며 토큰 절감 성공으로 보지 않는다.
- 당시 예정했던 다음 단계는 native draft-release workflow 실행이었으나, workflow 정의를 확인해 실행 시 tag와 공개 prerelease를 생성함을 발견해 보류했다. v0.5.8 runtime 다운로드 주소가 현재 404이므로 release asset이 유효해지기 전까지 기존 hook의 자동 설치 성공은 확인되지 않는다.
- `[x]` PR #33을 main에 squash 병합했다. merge commit은 `9b2aa892101dd776932743ecd9cc34ba41596402`이다.
- `[x]` PR #33의 Python 테스트 matrix(Windows/macOS/Linux × Python 3.11/3.13) 12개와 native bundle Windows, macOS ARM64, macOS Intel 3개가 모두 통과했다. Intel 첫 실행은 whisper.cpp clone 중 GitHub DNS 실패로만 실패했고, 같은 job 재실행에서 전체 빌드·검증이 통과했다.
- `[~]` v0.5.8 tag와 draft archive가 준비됐고 Codex arm64 ZIP의 체크섬 및 synthetic native-hook 흐름을 확인했다. Codex 실제 marketplace 설치·trust·모델 첫 질문은 아직 미검증이다.
- **출시 workflow 주의:** `.github/workflows/native-draft-release.yml`은 실행 시 version tag를 push하고 `gh release create --prerelease`로 prerelease를 공개한다. 이 workflow는 실행하지 않았다. `.github/workflows/release.yml`은 기존 버전 tag를 받아 draft만 만든다. v0.5.8 draft는 만들어졌으나 공개하지 않았고, draft asset은 인증된 maintainer download만 가능하다.
- 다음은 draft asset을 이용해 Codex plugin manager 설치 cache와 trust 상태를 갱신하고 실제 첫 문서 질문을 검증하는 것이다. 그 다음 Codex hook 기반 A/C 비용 반복과 OpenCode/Orca 실기 비용 비교를 진행한다. 공개 prerelease는 이 검증과 최종 검토 후에만 진행한다. 사용자 Orca 세션/provider quota가 없으면 해당 비용은 미측정으로 남긴다.


### 2026-12-04 — v0.5.8 draft 번들 및 native Codex hook 검증

- PR #33 코드 수정은 `9b2aa892101dd776932743ecd9cc34ba41596402`에, PR #34의 계획 문서 갱신은 `1c7f5af84b3b8fccd628b824fd1be256da036045`에 병합됐다.
- `v0.5.8` tag를 현재 main `1c7f5af84b3b8fccd628b824fd1be256da036045`에 연결했다. `[Prepare draft release run 47252810590](https://github.com/winter0123/tokensaver-docs/actions/runs/47252810590)`은 version validation 및 Windows/macOS ARM64/macOS x64 build, bundled executable smoke, OpenCode integration, archive checksum/assembly를 통과했다. 결과는 [v0.5.8 draft release](https://github.com/winter0123/tokensaver-docs/releases/tag/untagged-865af10f218130d8cb4c)이며 아직 공개되지 않았다.
- Draft의 `tokensaver-docs-codex-darwin-arm64.zip` (약 59 MiB)을 maintainer 인증으로 내려받고 release `checksums.txt`와 대조해 SHA-256 검증을 통과했다. 임시 디렉터리에서 그 archive의 실제 v0.5.8 binary를 추출해 실행했다.
- 해당 binary를 runtime으로 지정하고 main의 `marketplace-plugin/scripts/codex-hook.sh`에 합성 2행 `policy.md` 첫 문서 질문을 보냈다. 결과: hook exit 0, archive 생성, 10개 보관 파일, 추가 근거에 `seven days`와 `[L2]` 포함, stderr 없음. 이는 실제 native executable과 marketplace hook source의 통합 검증이다. Codex plugin manager가 설치한 hook을 호출하거나 모델이 답한 검증은 아니므로 실제 호스트 첫 질문/정확도 통과로 계산하지 않는다.
- Codex CLI 0.173.0에서 `codex plugin add tokensaver-docs@tokensaver --json`을 실행해 설치 cache를 다시 추가했고, 결과 경로는 `/Users/joy/.codex/plugins/cache/tokensaver/tokensaver-docs/0.5.8`이었다. 새 `codex-hook.sh` 최종 명령이 `sh "$root/scripts/run.sh" knowledge hook`으로 갱신된 것을 확인했다. 설정된 marketplace root 자체는 이미 최신이라 upgrade 결과 `upgradedRoots: []`였다.
- 실제 Codex CLI에서 synthetic `policy.md` 첫 질문을 실행했다. 조건은 Codex CLI 0.173.0, `gpt-6-luna`, ephemeral, workspace-write via `--approve-for-me`, hook trust bypass, draft native v0.5.8 binary를 지정한 임시 `TOKENSAVER_DOCS_RUNTIME_HOME`이다. 답은 “14 days after delivery. [L2]”로 정확했고 project archive에 파일 11개가 생겼다. usage: input 21,772 (cached 하위 분류 12,160), output 19, reasoning 0. 단일 합성 실행이므로 비용 절감 판정에서 제외한다.
- 이 CLI 테스트는 실제 Codex plugin cache의 hook을 실행했지만, trust를 우회했고 runtime을 임시 위치에 제공했다. 데스크톱 설치/trust UI 및 published v0.5.8의 기본 bootstrap은 아직 검증하지 않았다. v0.5.8 공개 prerelease는 하지 않았으며, draft만 준비돼 있다.
- 후속으로 Codex CLI plugin manager가 갱신한 설치 cache의 `codex-hook.sh`를 확인하고, A/C 단일 질문 비교를 실행했다. 데스크톱 설치/trust UI와 published runtime bootstrap은 여전히 미검증이다.
- 다음 단계는 비용을 늘리지 않고 우선 공개되지 않은 draft를 이용해 Codex desktop trust/설치 경로를 확인하는 것이다. 공개 전환은 실기 결과와 최종 검토 후 승인 단계로 둔다.


### 2026-12-04 — Codex A/C 미연결 기준 pilot

- TokenSaver on 조건(C)은 직전 Codex CLI 실행과 동일한 Codex CLI 0.173.0, `gpt-6-luna`, synthetic `policy.md`, 질문 `Using policy.md, what is the refund deadline? Cite the exact line number from the source.`를 사용했다. C의 이전 실행은 v0.5.8 draft native runtime을 임시 cache에 놓고 현재 Codex marketplace plugin hook을 활성화했으며 trust를 우회했다. 정확히 “14 days after delivery. [L2]”를 답하고 11개 archive 파일을 생성했다. Usage: input 21,772 (cached 하위분류 12,160), output 19, reasoning 0.
- TokenSaver off 조건(A)은 실제 `/Users/joy/.codex/config.toml`을 변경하지 않고 임시 `CODEX_HOME`을 만들었다. 현재 config/auth를 복사하고 오직 `plugins."tokensaver-docs@tokensaver".enabled`를 false로 바꿨으며, 같은 plugin cache를 참조하게 했다. 동일 model·문서·질문으로 Codex CLI 0.173.0을 실행했다. 정확한 “14 days after delivery” 및 줄 2 citation을 반환했고 TokenSaver archive는 생성되지 않았다. Usage: input 52,683 (cached 하위분류 45,440), output 197, reasoning 0. 이 실행에서 캐시 비활성화가 적용돼 archive가 없음을 함께 확인했다.
- 단일 pilot 산술: C−A input `−30,911` (`−58.7%`), output `−178`. 이는 조건별 1회 결과일 뿐이다. cache 토큰은 input의 하위분류이며 따로 더하지 않는다. C는 hook trust 우회와 임시 runtime 경로를 썼고, 세션별 plugin/tool 실행과 전체 host context 차이를 아직 구성 요소별로 분해하지 않았다. 따라서 58.7%를 토큰 절감 성과로 주장하지 않으며 A/C 비용 역전 원인도 판정하지 않는다.
- 제외한 시도: CLI `-c ...enabled=false` override는 plugin을 실제로 끄지 못해 archive가 생성됐으므로 A가 아니다. `--ignore-user-config` 실행은 다른 사용자 plugin/context까지 빠졌고 A와 같은 설정을 재현하지 못해 직접 비교에서 제외한다. 임시 `CODEX_HOME`의 `codex plugin list` 확인은 원격 catalog 조회 timeout으로 모델 호출 전 종료했으며 비용 표본이 아니다.
- 다음 실행: 먼저 token 예상과 event collector를 고정하고, 동일 임시 config 방법으로 조건별 10턴 완주 세션을 추가한다. 조건별 독립 실행 3회, 정확도/citation 판정, 중앙값/범위가 채워질 때까지 토큰 절감은 미검증이다. 데스크톱 trust UI와 공개 runtime bootstrap은 비용 pilot과 별개로 남아 있다.
- 기록 커밋 `c009052`는 원격 브랜치 `codex/docs-record-codex-one-turn-pilot`에 push됐음을 확인했다. 현재 GitHub API 및 `github.com` DNS 연결 오류로 PR 생성·상태를 확인하지 못했으므로, 병합된 변경으로 취급하지 않는다.


### 2026-12-04 — OpenCode 비문서 hi A/C 고정 비용 pilot

- 실제 OpenCode 2.4.4의 `debug config`에는 전역 config source로 `github:winter0123/tokensaver-docs#main::path:plugins/opencode`가 보였지만, `opencode plugin list` 출력에는 `orca-opencode-status-tui`만 보였다. 따라서 전역 설정을 그대로 둔 첫 시험은 A와 C의 plugin 상태가 같다고 입증할 수 없어 제외했다.
- 홈의 OpenCode 설정·설치 상태를 수정하지 않고 `/private/tmp/tokensaver-opencode-pilot.*` 아래에 같은 synthetic project A/C를 만들었다. `OPENCODE_CONFIG_DIR`를 빈 임시 config로 고정하고 `--standalone`을 사용했다. A에는 TokenSaver plugin을 두지 않고, C에는 main의 `plugins/opencode`를 project-local `.opencode/plugins/tokensaver-docs`로 복사했다. 두 조건 모두 `opencode v2.4.4`, `opencode/big-pickle`, 동일한 `hi` 입력, 새 대화로 3회씩 실행했다. C 세 로그 모두 OpenCode가 TokenSaver `index.js`를 loading plugin으로 읽은 흔적이 있다.
- 6개 실행은 모두 정상 종료(`reason=stop`), 비어 있지 않은 응답, tool call 0회, provider cost 0이었다. 실행 순서는 A1/C1, C2/A2, A3/C3으로 교차했다. 임시 설정에서 `opencode mcp list`는 `No MCP servers configured`를 반환했고, C 실행 로그에도 MCP handshake 또는 MCP tool 등록은 관찰되지 않았다. 이는 standalone CLI/plugin 경로 확인이며 Orca UI 검증은 아니다.
- OpenCode JSON usage에서 `input`은 non-cached input이고 `cache.read`/`cache.write`는 분리된 값이다. 전체 입력 문맥은 `input + cache.read + cache.write`; 전체 사용량은 여기에 output과 reasoning을 더했다. 중복 합산 없이 계산한 조건별 결과:

  | 조건 | non-cached input 중앙값/범위 | cache read 중앙값/범위 | prompt context 중앙값/범위 | output 중앙값/범위 | 전체 토큰 중앙값/범위 | CLI 시작~종료 중앙값/범위 |
  |---|---:|---:|---:|---:|---:|---:|
  | A: TokenSaver 없음 | 6,519 / 6,519–6,519 | 2,816 / 2,816–2,816 | 9,335 / 9,335–9,335 | 11 / 11–12 | 9,346 / 9,346–9,347 | 2.660초 / 2.311–3.208초 |
  | C: project-local TokenSaver | 8,443 / 5,755–8,443 | 2,816 / 2,816–5,504 | 11,259 / 11,259–11,259 | 12 / 12–12 | 11,271 / 11,271–11,271 | 2.654초 / 2.434–3.463초 |

- 이 단순 비문서 turn에서 C의 전체 사용량은 A보다 1,925토큰(20.6%) 많았다. 응답 길이는 각 29–35자였고 두 조건 모두 정답 품질 문제는 없었다. 요청 문맥 증가가 확인됐으므로 이 pilot은 문서 절감 성공 증거가 아니다. 시간은 OpenCode process 시작부터 종료까지의 debug-log timestamp 차이로, 앱 시작 비용을 포함하며 모델 추론만의 latency로 해석하지 않는다.
- 다음은 Orca UI의 실제 사용자 OpenCode session에서 같은 plugin-only/MCP 부재 및 `hi` 흐름을 확인하는 것이다. 이후 문서 A/C의 1·3·10턴 시험을 별도 진행한다. 이번 표본은 조건별 3회 기준을 채운 CLI 고정비 pilot일 뿐이며 provider/model이 다른 환경이나 Orca UI로 일반화하지 않는다.


### 2026-12-04 — OpenCode 문서 A/C 10턴 단일 pilot

- OpenCode 2.4.4, `opencode/big-pickle`, 임시 격리 config, 동일한 674행/49,950자 synthetic `policy.md`, 새 독립 세션으로 A(TokenSaver 없음)와 C(project-local TokenSaver)를 각각 10턴 실행했다. 로컬 v0.5.8 draft native runtime을 격리 경로에서 사용했고, provider cost는 모든 turn에서 0이었다. 임시 OpenCode 서버 및 세션 자료는 `/private/tmp` 아래에서만 만들고 종료했다.
- 문서의 핵심 사실은 반품 기한 14일(원문 224행), VAT 포함(448행), 파손 신고 48시간(672행)에 뒀다. 두 조건 모두 10개 질문에 정확히 답하고, `[L<n>]` 인용 및 예외/조건 답변도 맞았다. A는 첫 turn에 `read`를 한 번 호출한 뒤 문서를 다시 열지 않았다. C는 첫 turn의 `tokensaver_docs_context`와 prompt hook 기반 bounded evidence를 사용했다.
- 비중복 전체 usage(각 turn `input + cache.read + cache.write + output + reasoning`; cache를 input에 다시 더하지 않음) 누계는 A 205,183, C 133,715였다. 단일 짝 산술은 C−A −71,468(−34.8%)이다. 이 결과만으로 절감 성공을 선언하지 않는다. 조건별 독립 반복이 없고 합성 문서/CLI 환경이기 때문이다.
- 세션 context를 관찰한 결과, C는 같은 문서·같은 대화의 후속 질문에서 이미 전달된 refund/VAT/damage evidence를 2~10턴에 총 9회 다시 보냈다. A에는 재독서가 없었으므로, 이는 계획의 “같은 근거 반복 전송 0회” 기준에 실패한 구현 결함이다. 다만 반복 근거가 총량 차이에서 차지한 정확한 토큰 수는 별도로 집계하지 않았으며, 고정 호스트 문맥·이전 대화 비용과 나누어 인과 추정하지 않는다.
- 조치: OpenCode prompt hook이 세션별로 이미 전달한 줄 근거를 기억하고, 동일한 `[L<n>]`+내용 줄은 생략하며 새 쟁점에서 처음 발견된 줄만 추가하도록 수정한다. 명시적 원문 재검증 요청은 기존 재검증 흐름을 보존한다. 수정 뒤 자동 회귀를 확인하고, 동일 A/C 시나리오를 조건별 독립 세션 3회 이상 반복한다. 이 10턴 pilot은 참고용이며 출시 게이트의 반복 기준을 충족하지 않는다.


### 2026-12-04 — OpenCode 동일 근거 재주입 수정

- 10턴 pilot에서 확인한 후속 근거 반복을 막도록 `plugins/opencode/index.js`를 수정했다. 세션 상태에 이전에 전송한 `[L<n>]`+본문 줄을 보존하고, 다음 질문에서 동일한 줄을 다시 얻어도 prompt에 추가하지 않는다. 새로 검색된 줄만 추가하고, 원문 변경으로 줄 내용이 달라지면 변경된 내용을 전달한다.
- 사용자가 원문/원본을 다시 읽어 검증하라고 명시하면 기존 근거 중복 방지를 우회해 근거를 다시 전달한다. 상대경로로 적은 파일명과 이전 세션의 절대경로도 같은 파일로 정규화해 후속 첨부를 인식한다.
- `test_inline_attachment_supplies_archived_evidence_before_first_model_call` 회귀 시나리오를 확장했다. 같은 질문 반복에서 evidence와 추가 system guidance가 없는지, 원문 변경 뒤 새 줄이 오는지, 명시적 재검증에서 현재 줄이 다시 오는지 확인한다. OpenCode 관련 테스트 8개 전체 통과; 총 실행 145.287초. Bundle build 통과. 테스트는 로컬 v0.5.8 draft native runtime과 임시 패키지 경로로 실행했다.
- 코드 변경은 `codex/opencode-dedupe-evidence-20261204`에 있으며 PR #39로 올릴 예정이다. 아직 PR CI 및 실제 OpenCode 10턴 비용 재시험은 하지 않았다. 그러므로 “같은 근거 재전송 0회”는 구현 회귀 기준에서 통과했지만, 실제 호스트의 대화 비용 효과는 미검증이다.


### 2026-12-04 — OpenCode 수정 후 단일 10턴 A/C 재시험

- 같은 OpenCode 2.4.4, `opencode/big-pickle`, 격리 OpenCode 서버, 동일 synthetic `policy.md`와 원래 10개 질문을 사용했다. C에는 PR #39 코드 번들을 project-local plugin으로 설치했고, A에는 plugin을 두지 않았다. CLI 자동화의 stdin에는 heredoc 코드가 섞이지 않도록 `DEVNULL`을 명시했으며 API context에서 10개 사용자 메시지가 실제 질문인지와 스크립트 문자열 부재를 확인했다. provider cost는 두 세션 모두 0이었다.
- API의 비중복 usage(`input + cache.read + cache.write + output + reasoning`) 누계는 A 201,280, C 140,359였다. 한 쌍의 산술 차이는 C−A −60,921(−30.3%)이다. 10개 응답 모두 14일 반품, VAT 포함, 파손 48시간 사실과 `[L<n>]` 출처를 정확히 답했다. A는 첫 질문에서 `read` 1회, 후속 재독서 0회였다.
- C의 prompt context에는 evidence 포함 user message가 4개 있었다. 부가세 `[L447-L450]`, 파손 `[L671-L674]`, 반품 `[L223-L226]`은 각 쟁점에서 처음 한 번씩만 보냈고, 같은 줄은 후속 질문에 재전송하지 않았다. 나머지 한 message는 무관한 administrative note 발췌(`[L95…]`)였다. 따라서 동일 근거 중복 기준은 이 한 세션에서 통과했지만 검색 결과 정밀도 기준은 아직 실패다.
- 단일 A/C 짝이므로 30.3%를 재현된 절감률로 일반화하지 않는다. 최초 post-fix 시도 중 한 세션은 OpenCode child process가 자동화 heredoc을 stdin으로 받아 질문에 실행 스크립트가 섞여 무효 처리했다. 위 측정은 새 session에서 stdin을 차단해 다시 실행한 정상 대화이며 API 기록에서도 스크립트 혼입이 없음을 확인했다.
- PR #39 CI 첫 실행은 기존 `test_model_plugin.py`가 동일 evidence가 다시 붙는다고 기대해 실패했다. 테스트 fixture를 새 쟁점에는 새 evidence를, 명시적 원문 재검증에는 같은 evidence를 보내는지 확인하도록 수정했다. 최종 `test_model_plugin.py` 47개와 `test_opencode_plugin.py` 8개가 통과했고, Python matrix 12개 및 native macOS ARM64/Intel/Windows build도 모두 통과했다. PR #39는 2026-12-04 `ca84d46`으로 main에 병합됐다.


### 2026-12-04 — OpenCode 수정 후 3쌍 A/C 10턴 반복

- 조건: OpenCode 2.4.4, `opencode/big-pickle`, 동일 synthetic `policy.md`(674행/49,950자), 동일한 10개 질문, 같은 isolated config/data. A는 project-local TokenSaver plugin 없음, C는 PR #39 수정 번들. 각 조건 3개 독립 session, 총 6개 session. 자동 CLI의 stdin은 차단했고 API에서 사용자 질문 문자열 일치, 10턴 완주, 스크립트 혼입 부재를 각각 확인했다. 모든 호출의 provider cost는 0.
- session별 전체 usage(각 assistant turn `input + cache.read + cache.write + output + reasoning`, cache 중복 합산 없음):

  | 조건/세션 | 10턴 총 token | read tool | evidence 사용자 메시지 | 답·citation |
  |---|---:|---:|---:|---|
  | A1 `ses_dc06b9787ffek3a3aSFMUNJXMX` | 201,280 | 1 | 0 | 10/10 정확 |
  | A2 `ses_dc0613099ffecgo15nVyewlM5j` | 214,280 | 1 | 0 | 10/10 정확 |
  | A3 `ses_dc05f63dcffeHbRPKEeH2Ea4M2` | 215,652 | 1 | 0 | 10/10 정확 |
  | C1 `ses_dc06f0c62ffesnZr7cAYFGJS6U` | 140,359 | 0 | 4 | 10/10 정확 |
  | C2 `ses_dc060bf78ffeewlMq9Mwp0iOrB` | 144,833 | 0 | 3 | 10/10 정확 |
  | C3 `ses_dc05f0eecffepQjPV6MN9D5fOz` | 124,816 | 0 | 3 | 10/10 정확 |

- A 중앙값/범위는 214,280 / 201,280–215,652, C는 140,359 / 124,816–144,833다. 동일 순서로 짝지은 A→C 차이는 −60,921(−30.3%), −69,447(−32.4%), −90,836(−42.1%); paired 감소율 중앙값 32.4%다. 조건 중앙값 간 차이는 −73,921(−34.5%)다. 하나의 모델·프로젝트 synthetic fixture에서만 얻은 3쌍이므로 전체 제품 성과로 확대하지 않는다.
- 수정 C에서 동일한 근거 줄은 같은 세션 후속 질문에 다시 삽입되지 않았다. C2/C3는 각 VAT·파손·반품의 새 쟁점마다 한 번씩 evidence를 전달했다. C1은 같은 세 가지 외에 무관한 administrative note `[L95…]`가 한 번 더 포함됐으므로 검색 excerpt 정밀도 개선은 남았다.
- 모든 A/C 세션의 핵심 정답은 14일 반품(`[L224]`), VAT 포함(`[L448]`), 파손 48시간(`[L672]`)이었다. A는 세 세션 모두 원문 read를 첫 문서 질문에서 1회 사용했고 후속 read는 없었다. C는 0회의 모델 read 도구 호출로 bounded evidence를 전달했다. 다른 지원 호스트/파일 종류는 검증하지 않았다.
- PR #39 Python OS/Python matrix 12개와 native macOS ARM64/Intel/Windows build가 모두 통과했고, merge commit `ca84d46`으로 main에 반영됐다.


### 2026-12-04 — Codex A/C 10턴 pilot과 검색 순위 결함

- 환경: Codex CLI 0.173.0, `gpt-6-luna`, 동일 674행/49,950자 synthetic `policy.md`, 같은 10개 질문, 임시 `CODEX_HOME` 2개(A TokenSaver off, C TokenSaver on), 동일 plugin cache, 별도 project copy. 호출은 `stdin=DEVNULL`로 실행해 자동화 스크립트가 prompt에 섞이지 않게 했다. C는 로컬 v0.5.8 runtime 경로와 hook-trust 우회를 사용했다. 이 결과는 Codex 데스크톱 기본 설치/권한 UX를 대표하지 않는다.
- 한 번씩 완주한 참고 실행의 토큰 합계(각 응답의 `input_tokens + output_tokens + reasoning_output_tokens`; cached input은 input의 하위 분류로 중복 합산하지 않음): A 입력 1,882,883 / 출력 3,461 / reasoning 80, 총 1,886,424. C 입력 1,219,155 / 출력 1,227 / reasoning 0, 총 1,220,382. C−A는 −666,042(−35.3%)이나 답 품질 실패가 있어 절감 결과로 인정하지 않는다. 조건별 표본 1회뿐이므로 반복 중앙값도 없다.
- A session `01a23fb3-13e0-7931-b974-1e56549a265d`는 10턴 중 VAT 질문 3회가 모두 `[L228]`을 인용했다. 실제 VAT 조항은 `[L448]`이고 L228은 무관한 Administrative Note다. C session `01a23fb4-4bd5-7ca1-a171-e725ee119ba9`는 첫 환불 질문에서 “제공 근거로는 알 수 없다”고 답했다. hook가 주입한 500-token 근거는 `[L3]`부터 시작하는 Administrative Note였고 refund 조항 `[L224]`를 포함하지 않았다. C의 뒤이은 VAT/배송손상/반품 질의 9개는 맞는 조항을 인용했다. 따라서 A는 7/10, C는 9/10 정답·citation이나 첫 필수 질문이 실패해 두 실행 모두 품질 게이트 불통과다.
- 원인: `context_records()`가 query의 흔한 영어 단어(`is`, `the`, `using`, `what`, `cite`, `source`)까지 검색어로 점수화하고 본문에서 부분 문자열로 비교했다. 반복 Administrative Note가 이런 단어를 계속 포함해 실제 `Refunds` 절보다 높은 점수를 얻었다. 같은 hook prompt를 현재 Python source로 재현해 환불 근거가 빠지는 것을 확인했다.
- 조치: `tokensaver_docs/context.py`에서 흔한 질문·citation 보조어를 제외해 핵심 검색어로만 절 순위를 매기고, 165개 반복 관리 메모 뒤에 있는 환불 조항을 첫 excerpt로 반환하는 회귀 테스트를 추가했다. 대상 테스트 `test_common_question_words_do_not_rank_repeated_admin_notes_over_clause` 통과. 실제 hook 재현에서도 `[L223-L225]`의 14일 근거가 주입되는 것을 확인했다.
- 수정 후 재실행: 현재 수정된 Python source를 가리키는 임시 로컬 runtime wrapper로 새 C 세션을 시작했다. 1~7턴은 환불 `[L224]`, VAT `[L448]`, 손상 `[L672]` 등 정답과 citation이 모두 맞았다. 8턴 시작 때 Codex가 사용량 한도 도달 및 2027-01-03 13:13 재시도 안내를 반환해 CLI exit code 1, JSON usage 없이 종료됐다. 따라서 이 7턴은 기능 회귀 확인에만 사용하며 10턴 비용 표본으로 세지 않는다. 제한 상태에서 추가 호출은 진행하지 않았다.
- 자동 테스트: 전체 396개 통과, 12개 환경 제한 skip. 단, 첫 전체 실행은 sandbox에서 기본 사용자 cache 경로에 lockfile을 만들 수 없어 1건 실패했다. `TOKENSAVER_DOCS_CACHE_DIR=/private/tmp/tokensaver-test-cache-full`로 격리해 재실행했고 모두 통과했다. 세부 suite는 context 22개, knowledge 36개, rollout 18개 통과. 실제 hook 재현도 `[L223-L225]` 환불 근거를 첫 excerpt로 주입했다.
- 다음: PR CI를 완료한다. Codex 사용량이 다시 허용될 때 A/C 새 독립 세션을 시작한다. 조건별 3회, 각 10개 답의 정답/citation 평가를 통과하기 전에는 token 차이를 성공률에 포함하지 않는다. 네트워크 실패 및 입력 오염이 포함된 exploratory rollout은 표본에서 제외한다.


### 2026-12-04 — OpenCode 실제 전역 plugin과 draft runtime 확인

- `opencode` 2.4.4 daemon이 실행 중임을 확인했다. `~/.config/opencode/opencode.json`에는 `github:winter0123/tokensaver-docs#main::path:plugins/opencode`, `opencode mcp list`는 비어 있었다. `opencode plugin list`는 이 GitHub plugin을 표시하지 않았지만, 임시 project에서 문서 질문을 보냈을 때 실제 `tokensaver_docs_context` tool이 호출돼 plugin 로드는 확인됐다. 즉 OpenCode plugin 경로는 동작하며 MCP는 필요하지 않다.
- 새 임시 project에서 `hi` 질문은 `opencode/big-pickle`로 약 5.8초 뒤 응답했다. 다만 빈 폴더 탐색 때문에 glob/shell 도구 2개를 사용하고 “여기서 무엇을 할까요?”라고 답했다. 최근 저장된 기존 Greeting 세션도 성공했으므로 현재 관측만으로 호스트가 전반적으로 무응답이라고 결론 내릴 수는 없다. 비용은 0이었다.
- 같은 project의 `policy.md` 환불 기한 질문에서 TokenSaver tool이 실행됐지만 runtime launcher는 `v0.5.8` GitHub Release 자산을 다운로드하다 404를 반환했다. GitHub release API상 v0.5.8은 `isDraft=true`; asset download URLs는 `untagged-*` 아래다. 그 뒤 model은 `grep`/`read`로 원문을 직접 열고 답해 14일 `[L2]`를 맞혔으나 plugin archive/evidence 및 토큰 절감은 실패했다. fallback direct-read는 제품이 보장하는 TokenSaver 경로로 세면 안 된다.
- 결론/후속: 지금 가장 시급한 배포 blocker는 자동 bootstrap이 v0.5.8 draft release에 고정된 점이다. v0.5.8 native binary는 PR #40의 검색 순위 수정 전 빌드됐으므로 공개만으로는 충분하지 않다. 현재 main 코드로 새 version의 native runtime/package를 빌드해 공개해야 한다. public release 발행은 별도의 외부 공개 행위라 이 작업에서 하지 않았다. 공개 전/후 smoke와 오류 시 fail-closed 동작도 다시 검증한다.
- 완화: OpenCode 및 Codex/일반 skill에 TokenSaver tool/runtime 오류가 나면 정확한 원인을 보고하고 중단하며, 원문을 generic filesystem tool로 다시 열지 말라는 지침을 추가했다. 플러그인 패키지 검사 2개가 통과했다. 이는 전체 문서 fallback으로 생기는 추가 토큰 낭비를 막는 완화이며, 공개 runtime URL이 수정될 때까지 자동 archive/evidence 기능 자체는 실패 상태다.


### 2026-12-04 — Codex 검색 순위 수정과 PR #40 병합

- `tokensaver_docs/context.py` 검색어 점수에서 흔한 영어 질문/citation 보조어를 제외했다. 기존 점수기는 `is`, `the`, `using`, `cite`, `source` 같은 단어가 반복 관리 메모의 본문에 들어간다는 이유로 실제 조항보다 메모를 우선할 수 있었다. 165개 반복 관리 메모 뒤에 있는 환불 clause를 우선 발췌하는 회귀 테스트를 추가했다.
- PR #40은 runtime 오류가 난 경우 TokenSaver skill이 원문을 generic read/search로 직접 여는 fallback을 하지 않고 오류를 알리게 했다. 이로써 bootstrap이 안 될 때 문서 전문을 다시 넣어 토큰을 더 쓰는 것을 줄인다. 자동 archive/evidence 동작 자체는 runtime release가 해결할 때까지 여전히 실패한다.
- 검증: context 22, knowledge 36, Codex rollout 18 및 전체 396 test 통과(12 환경 skip). PR #40 Python OS/Python matrix 12개와 native macOS ARM64/Intel, Windows 3개 모두 통과. PR #40은 merge commit `9074a6896293d0b956fed773972a6d1e626b0584`로 main에 반영됐다.
- 실기 한계: 수정된 local runtime의 Codex C session은 첫 7개 답과 citation이 정확했지만, 8번째 turn 전에 CLI usage limit에 걸렸다. 이 세션은 10턴 비용 표본으로 세지 않는다. A/C 조건별 독립 3회 비용·품질 검증은 여전히 미완료다.
- 다음 실행: 최신 main에서 native runtime을 새 version으로 빌드하고 공개 가능한 package를 준비한다. 이미 v0.5.8 tag/release가 존재하며 해당 binary는 PR #40 코드보다 이전이다. 새 public release를 만들려면 version bump·native builds·checksum validation·사용자 공개 승인이 필요하다. Codex 비용 표본은 usage limit 해제 뒤 별도 진행한다.


### 2026-12-04~07 — v0.5.9 런타임 후보 준비 및 공개

- 기준점: `main` commit `0027e3d424ae4b6b74cbf5dda847a8fb3daa3dec` (PR #41 계획 갱신 포함). 작업 브랜치 `codex/v0.5.9-runtime-release-candidate`에서 PR #40 검색 순위 수정이 포함된 source runtime을 v0.5.9로 패키징했다. v0.5.8은 draft이고 기본 bootstrap URL이 404였으므로 새 버전이 필요했다.
- v0.5.9 버전 동기화 대상: Python package, OpenCode plugin/package/runtime launcher, Codex marketplace manifest와 shell/PowerShell hook 및 launcher, marketplace 문서와 skill pin, package cache test. `test_source_package_versions_match`를 확장해 모든 실행 경로의 버전 핀이 `tokensaver_docs.__version__`과 일치하는지 검사한다.
- 검증: `git diff --check` 통과. 버전 일치 및 bundle 덮어쓰기 방지 대상 테스트 통과. 전체 suite `TOKENSAVER_DOCS_CACHE_DIR=/private/tmp/tokensaver-test-cache-v059 .venv/bin/python -m unittest discover -s tests -v`: 396 passed, 12 skipped. 이 결과는 source/test 검증이며 native release build와 실제 host bootstrap 통과를 뜻하지 않는다.
- 출시 자동화 경계: `.github/workflows/native-draft-release.yml`은 main의 `pyproject.toml`/`tokensaver_docs/__init__.py` 버전 변경 시 native Windows/macOS 빌드 후 tag를 push하고 `gh release create --prerelease`로 공개 release를 만든다. PR #42 병합에 대한 사용자의 승인을 받아 v0.5.9를 실제 발행했다. 최초 release workflow에서 macOS Intel job이 실패해 release 생성이 보류됐으나, 해당 job만 재실행해 세 플랫폼 모두 성공시켰다.
- PR #42: https://github.com/winter0123/tokensaver-docs/pull/42 는 2026-12-04에 main commit `555ad72f8f0934678837da29a7437ed2313377b1`로 병합됐다. PR CI의 Python OS/Python matrix 12개와 native Windows, macOS ARM64, macOS Intel build·실행파일 smoke·package·OpenCode 연동 검사가 통과했다. 최종 PR workflow: https://github.com/winter0123/tokensaver-docs/actions/runs/47296962180. 문서 기록 커밋 뒤 중복 실행된 Ubuntu 3.11 job에서 소유 프로세스의 자식 종료 타이밍 테스트가 한 번 실패했지만, 동일 커밋의 재실행과 별도 matrix 실행에서 통과했다.
- 공개 prerelease workflow https://github.com/winter0123/tokensaver-docs/actions/runs/47300065462 는 최초 macOS Intel job 실패로 release를 만들지 못했다. 실패 job만 재실행하자 Intel을 포함한 세 플랫폼 모두 통과했고, workflow 전체 성공으로 종료됐다. 이 재실행은 환경/일시 실패를 해결했으며 이번 기록만으로 최초 실패 원인을 확정하지 않는다.
- 공개 release: [TokenSaver Docs v0.5.9](https://github.com/winter0123/tokensaver-docs/releases/tag/v0.5.9), tag `v0.5.9`, `isDraft=false`, `isPrerelease=true`; Codex/Claude/OpenCode 및 공용 Windows/macOS archive 총 12개, checksums와 설치 스크립트가 게시됐다. Codex macOS ARM64 bootstrap URL에 `curl -I -L`을 실행해 302 뒤 HTTP 200 및 62,254,243 byte asset을 확인했다. 실제 archive를 다운로드해 SHA-256 `16305d1839d6a48c1a5f909deb0a9f8c164982b5d11e9010f99b40138a1c253a`가 공개 `checksums.txt`와 일치함을 검증했다. 이는 자산 제공/무결성 확인이며 사용자의 로컬 Codex plugin install/trust 및 첫 문서 질의 성공을 뜻하지 않는다.
- 남음: v0.5.9의 공개 자산과 Codex macOS ARM64 ZIP checksum은 확인했다. 설치·신뢰 UI와 실제 Codex/OpenCode 문서 대화는 아직 미검증이다. Codex usage cap 해제 후 A/C 3쌍 10턴 비용 측정, Orca 실기, Reader·이미지 선택 UI, Claude/Windows 실기 검증을 진행한다. v0.5.9 공개만으로 출시 토큰절감 효과를 승인하지 않는다.
