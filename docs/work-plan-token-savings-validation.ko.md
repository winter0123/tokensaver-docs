# 전체 대화 토큰 절감 검증·개선 계획

작성일: 2026-11-30
상태: 진행 중 · 출시 판정 보류
목표: 문서 기능이 실행됐는지가 아니라, 사용자가 같은 품질의 답을 얻을 때 문서 관련 대화 전체 토큰이 실제로 줄었는지 호스트별로 확인한다.

이 문서는 자동 문서 처리의 미완료 작업을 한 항목씩 추적하는 기준 문서다. 코드 변경, 자동화 테스트, 실제 호스트 실행, 토큰 계측을 서로 다른 증거로 기록한다. 테스트 통과만으로 실제 사용이나 절감을 완료 처리하지 않는다.

## 판정 규칙

- `[x]` 완료: 해당 항목의 완료 기준을 명시한 증거가 있고, 증거 위치와 실행 조건을 기록했다.
- `[~]` 부분 완료: 코드나 자동화 테스트는 있으나 실제 호스트·입력 조건·정량 기준 중 하나 이상이 검증되지 않았다.
- `[ ]` 미완료: 구현 또는 필수 검증이 남았다.
- `미측정`: 현재 자료로 결론을 내릴 수 없다. 절감으로 간주하지 않는다.
- 실험 결과는 호스트/버전/모델/권한/설정/문서/대화 ID를 기록한다. 단일 실행은 참고값이며, 조건별 최소 3회 반복 후 중앙값과 범위를 제시해야 최종 비교에 쓴다.
- 답변이 틀리거나 기한·예외·표의 조건을 놓친 실행은 토큰 절감 성공으로 계산하지 않는다.

## 현재 판정

| 계획 | 현재 상태 | 확인된 내용 | 남은 핵심 검증 |
|---|---|---|---|
| 1. 자동 실행 누락 지점 | `[~]` | Codex 직접 파일 경로 훅과 OpenCode 첨부 경로가 구현되고 모의/통합 테스트가 있다. | Codex의 신뢰 허용 전 설치 흐름, 데스크톱 첨부, 호스트별 첫 모델 요청 관측, 파일명 없는 첫 질문을 실제 앱에서 확인한다. |
| 2. 사용자 행동별 처리 | `[~]` | 변환, 문서 질문, 복수 Markdown, 후속 표현, 연구 라우팅, 편집 제외를 다루는 테스트가 있다. | 두 호스트에서 모델 응답까지 포함한 실제 비교·요약·저장·새 대화 재검색 흐름이 필요하다. |
| 3. 원문 최초 전달 시점 | `[~]` | OpenCode 프롬프트 변환과 Codex 추가 문맥 훅 코드가 있다. | 첫 요청의 원문/근거/지시 중복을 실제 호스트에서 확인하지 못했다. Codex도 사용자 프롬프트/호스트 안내/플러그인 문맥을 분리해야 한다. |
| 4. 원본 1회 보관·질문별 전송량 | `[~]` | 프로젝트 보관, 버전 관리, 근거 제한, 일부 캐시 재사용 테스트가 있다. | 같은 대화의 반복 근거와 호스트 대화 이력 비용을 분리한 turn-by-turn 계측이 없다. Codex 10회 누적 역전 원인이 미확정이다. |
| 5. 모델·이미지 선택 | `[~]` | 기본 로컬 처리, 이미지 모드/저장 경로, 선택/동의, 별도 reader 설정 테스트가 있다. | 실제 일반 사용자 흐름과 reader 포함 총 입출력 토큰·정확도를 함께 비교하지 않았다. |
| 6. 출시 판정 | `[ ]` | macOS arm64에서 단일 장문 시험과 전체 자동화 테스트가 기록돼 있다. | 조건별 반복, 비문서 대조군, 질문별 원인 분해, 실제 PDF/두 파일/연구/Claude/다른 OS 검증이 남았다. |

최신 확인된 전체 회귀 실행(커밋 `67ba9c44316cb15bd4530677db29462f817a5405`, Actions run `46387135248`)은 Ubuntu·macOS·Windows × Python 3.11·3.13 6개 조합에서 모두 통과했다. Ubuntu Python 3.11 기준 352개 테스트 실행, 11개 환경 조건 skip이며 `pip check`도 통과했다. 이는 구현 회귀 검사 결과이지 실제 사용성·전송량·누적 토큰 절감을 통과했다는 뜻은 아니다. 과거 기록의 구형 `qa/official-docs-20261105/test_audio_url.py` 경로는 현재 기능 브랜치 트리에 존재하지 않아, 해당 수집 오류는 현재 브랜치의 테스트 범위에 포함되지 않는다.

## 현재까지의 토큰 측정과 해석

### Codex: 사용자가 질문별로 다시 나눈 실행 기록

| 체크포인트 | 미연결 | 연결·훅 허용 | 연결군 차이 |
|---|---:|---:|---:|
| 첫 질문 | 51,520 | 17,425 | 34,095 절약 |
| 두 번째 질문 1회 | 17,480 | 23,524 | 6,044 추가 |
| 7회 누적 | 157,008 | 159,736 | 2,728 추가, 누적 역전 구간 |
| 10회 누적 | 210,244 | 231,419 | 21,175 추가 |

이 기록에서는 2~10번째 질문에 양쪽 모두 문서 도구 호출이 없었다. 연결군 로그에 674자 문서 근거가 한 번 있었고, 별도로 22,550자 호스트 스킬/환경 안내가 기록된 것으로 사용자가 확인했다. 현재 저장소에는 이 원시 대화 로그와 각 문맥 구성 요소별 토큰 계측이 없다. 따라서 22,550자가 연결군의 6,000토큰/턴 차이를 설명하는지, 다른 스킬 목록·대화 이력·호스트 안내가 얼마를 차지하는지 아직 판정할 수 없다. 이 수치는 Codex용 동일 조건 대조 실험의 출발점으로 보존한다.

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

- `[~]` **Codex 설치 상태 코드·문서 기준선**: 기본 프로젝트 활성화는 훅을 등록하지 않고, `--codex-project-hooks`를 명시한 경우에만 `UserPromptSubmit`/`Stop` 훅을 기록한다. 전용 단위 테스트와 설치 문서를 추가해 등록 상태와 호스트 신뢰/승인을 구분했다. 실제 Codex 새 설정 디렉터리에서 미설치·등록만·프로젝트 신뢰·훅 승인 상태를 각각 실행한 검증은 남아 있다.
- `[ ]` **첫 질문 유형별 실제 호스트 시험**: (a) 파일 첨부만, (b) 프로젝트 상대 경로, (c) 절대 경로, (d) 파일명 없는 문서 질문, (e) 변환 요청을 Codex와 OpenCode에서 각각 실행한다.
- `[ ]` 각 조건에서 답변 정확성, 원본 저장 여부, Markdown/이미지 파일 위치, 훅/MCP/플러그인 경로 호출, 실패 원인을 기록한다.
- `[~]` Codex 경로 훅의 단위 테스트를 프로젝트 상대경로·프로젝트 내부 절대경로·프로젝트 외부 경로 차단·경로 없는 첨부 질문까지 확장했다. 마지막 경우에는 훅이 첨부를 추측하지 않고 아무 근거도 추가하지 않는다.
- Codex `UserPromptSubmit` 공식 입력 스키마에는 `prompt`와 `cwd` 등이 있지만 별도 첨부 배열은 없다. `transcript_path`는 안정적인 인터페이스가 아니므로 이를 파일 첨부 발견의 근거로 사용하지 않는다. 파일 경로가 노출되지 않는 첨부 전용 첫 질문은 실제 Codex 앱에서 별도 검증해야 한다.
- `[ ]` 플러그인 지정을 하지 않은 일반 사용자 질문에서도 호스트가 실제로 해당 기능을 선택하는지 확인한다. 스킬 설명의 존재만으로 자동 실행 통과를 주지 않는다.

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
| U2 | 두 문서를 비교하고 공통점·차이점·예외 질문 | 복수 Markdown, PDF 2개, PDF+Markdown 및 DOCX+Markdown Codex 복수 경로 근거 테스트 | `[~]` 실제 모델 비교 정확도 미검증 |
| U3 | 파일명을 다시 말하지 않고 “그럼 부가세/예외는?” 후속 질문 | Codex 세션에서 최대 4개 직접 지정 문서의 보관 버전을 24시간 고정하고 동일 세션 후속 질문에 재사용 | `[~]` 실제 호스트 세션의 근거 누락/중복 및 토큰 미검증 |
| U4 | 전체 요약 | Python의 섹션별 근거·예산 초과·`next` 테스트와 OpenCode의 `truncated/next` 후속 bounded read 테스트 | `[~]` 실제 모델 답변이 모든 주요 섹션·예외를 반영하는지 미검증 |
| U5 | 조사 후 보고서/원본을 프로젝트에 저장하고 새 대화에서 검색 | 보고서 캡처·원본 인용·늦은 근거 업데이트 Python 테스트, OpenCode capture tool 및 새 세션 search tool 테스트 | `[~]` 실제 모델이 조사 보고서를 작성하고 답변 정확도·최종 request 비용을 검증하는 종단 흐름 미측정 |
| U6 | README/MD의 오타를 고치거나 기존 문서를 편집 | Codex 훅과 OpenCode source hook에서 영어·한국어 수정/추가/삽입 의도를 읽기 근거 라우팅에서 제외하는 테스트 | `[~]` 실제 호스트에서 편집 정확도와 부작용 0회 미검증 |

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
- `[~]` OpenCode U5 경로는 새 session ID에서 `tokensaver_docs_search_research`로 기존 archive를 검색하는 코드와 `test_v2_research_capture_and_fresh_chat_search_use_archive_tools`가 있다. 실제 OpenCode 호스트에서 새 대화의 모델 답변 정확도·원본 재변환 0회는 미검증이다.
- `[~]` Codex 동일 세션은 원본 파일 이동 후에도 이전 archive version을 참조하는 경로와 `test_same_session_follow_up_uses_archive_after_original_is_moved`가 있다. 실제 Codex 호스트에서 출처 경로·인용 표시가 유지되는지는 미검증이다.
- `[ ]` 짧은 문서에서는 Markdown 전문 payload와 검색 발췌 payload를 실제 동일 토크나이저로 비교한다. 출처/메타데이터/호스트 안내를 포함한 최종 JSON 바이트도 잰다.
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

### 단계 A — Codex 비용 원인 분리

- `[ ]` 6절 A~D 실제 Codex 대조 실험 수행. 조건별 3개 이상의 정상 종료된 독립 세션 로그가 필요하며, 현재는 로컬 rollout 원본이 없어 미실행이다.
- `[x]` raw 로그를 저장소에 커밋하지 않고 로컬에서 redacted JSON으로만 집계하는 분석기, 세션 ID 해시화, 집계 토큰의 한계, cached input의 하위 분류 규칙을 문서화했다. 실제 사용자 로그/보관 경로 기록은 실험 시작 후 채워야 한다.
- `[ ]` 코드 수정 필요성이 확인되면 소유 문맥만 수정하고 동일 대조 실험을 재실행.

### 단계 B — 자동 사용자 흐름

- `[~]` U1~U6에 대한 Codex/OpenCode 코드 경계 테스트를 추가하고 OS/Python 6개 조합에서 통과시켰다. 실제 Codex·OpenCode 사용 흐름의 3회 반복은 미실행이다.
- `[~]` 코드 테스트에서 PDF/Markdown 다중 출처, 예외 근거, bounded summary 이어 읽기, 이미지 asset 보존, research report archive 및 새 대화 검색을 확인했다. 실제 모델 답변의 정답률·예외 누락·새 대화 품질은 미측정이다.
- `[ ]` 실제 호스트 반복 실행에서 실패·수동 개입·경로 재질문·잘못된 보관을 성공률과 비용 집계에 포함한다.

### 단계 C — 원문 전달·반복 비용

- `[~]` OpenCode plugin prompt-hook 경계에서 긴 inline 원문이 bounded evidence로 교체되는 source-level 테스트가 통과했다. 실제 OpenCode 최종 request trace 및 Codex CLI/데스크톱 첫 요청 경계는 미측정이다.
- `[~]` OpenCode 같은 세션 후속 질문의 source 재사용과 새 대화 archive 검색 경로 테스트가 통과했다. 실제 호스트의 1/3/10턴 누적 비용과 이동/수정된 원본 흐름은 미측정이다.
- `[~]` 코드 테스트는 장문 Markdown, 텍스트 PDF 2개, PDF+Markdown, 복수 Markdown, 표/예외, 연결 이미지 변경을 포함한다. 실제 호스트 종단 비교는 미측정이다.

### Codex 실제 호스트 smoke test — 사용자 PC에서 수행

- `[ ]` 최신 `tokensaver-docs-feature-release-preview` 아티팩트에서 본인 Mac CPU에 맞는 통합 ZIP을 내려받고 압축을 푼다. macOS 설치 스크립트 `sh install.command`를 실행하고 Codex를 선택한다(선택 번호 2). Codex CLI가 설치돼 있지 않으면 먼저 Codex CLI를 설치한다.
- `[ ]` 설치 직후 터미널에서 `codex --version`, `codex plugin marketplace list`, `codex plugin list --json`을 실행해 CLI 버전·등록된 marketplace·TokenSaver의 installed/enabled 상태를 기록한다.
- `[ ]` Codex를 재시작하고 프로젝트를 연다. `/plugins`에서 TokenSaver Docs가 enabled인지 확인한다. 비활성 상태면 선택 후 Space로 활성화한다. `/hooks`에서 플러그인 번들의 `UserPromptSubmit` 훅을 검토·신뢰한다.
- `[ ]` 새 대화에서 아래 명시 경로 질문을 실행한다: `docs/advanced-usage.ko.md에서 UserPromptSubmit 입력에 파일 첨부 경로가 없을 때의 제한과 우회 방법을 요약해줘.` 답변에 “명시적 프로젝트 상대경로 또는 TokenSaver 문서 도구”가 포함되는지, 관련 출처 문맥이 누락되지 않는지 확인한다.
- `[ ]` 같은 대화의 후속 질문 `그럼 다음 문서 질문에서는 파일 경로를 어떻게 지정해야 해?`를 실행해 세션 문서 연결이 유지되는지 확인한다. 새 대화를 열면 세션 연결을 상속하지 않는 점도 별도 확인한다.
- `[ ]` 기록할 항목: OS/CPU, Codex CLI 버전, plugin list의 TokenSaver 항목, `/plugins` enabled 상태, `/hooks` trust 상태, 첫 질문과 후속 질문의 답변 정확도, 실패/수동 개입 여부. API key·토큰·개인 경로는 결과 공유 전에 제거한다.
- 이 테스트는 명시 경로가 포함된 Codex 훅 흐름만 검증한다. 경로가 없는 첨부의 자동 발견은 현재 `UserPromptSubmit` 스키마에서 지원하지 않으므로 이 테스트의 통과 기준에 포함하지 않는다.

### 단계 D — 모델/이미지/플랫폼

- `[~]` 모델 선택/동의 범위, 비전 미지원 fallback, save-path, 이미지 캐시 재사용·해시 변경 재분석, Reader payload 추정 테스트가 통과했다. 실제 UI와 reader+주 모델 청구량 합산 비교는 미측정이다.
- `[ ]` Claude Code는 로그인 후 같은 사용 흐름을 시험한다. 로그인이 되지 않으면 출시 범위를 “미측정”으로 제한한다.
- `[~]` installer·manifest·체크섬·번들 파일 선택은 fixture 회귀 테스트를 통과했다. 실제 PyInstaller/Bun 네이티브 빌드와 macOS arm64/x64·Windows x64용 에이전트 ZIP 9종 및 통합 ZIP 3종 조립도 기능 브랜치 CI에서 통과했다([run 46387697493](https://github.com/winter0123/tokensaver-docs/actions/runs/46387697493)). 다만 사용자 PC에 설치한 뒤 Codex/Claude Code/OpenCode가 플러그인을 등록·로드하고 새 세션에서 실제 질의를 수행하는 검증은 미실행이다.

### 단계 E — 출시 게이트

- `[x]` 전체 `tests` 회귀 suite와 패키징/manifest fixture 검증이 GitHub Actions Ubuntu·macOS·Windows × Python 3.11·3.13 6개 조합에서 통과했다. [Packaging source test](https://github.com/winter0123/tokensaver-docs/actions/runs/46356451532).
- `[ ]` 실제 호스트별 정답률, archive 생성률, 문서 재분석 호출, 비문서 개입, 1/3/10턴 누적 토큰을 함께 판정한다.
- `[ ]` 최종 보고서에 조건별 반복 횟수, 중앙값/범위, 미측정 항목, 실패율, 지원 범위를 적는다.
- `[ ]` Codex에서 후속 턴 누적 비용이 계속 증가한다면 원인이 설명되고 사용자 총 대화량이 줄었다는 반복 증거가 나오기 전까지 자동 최적화 출시를 보류한다.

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

