---
name: tokensaver-docs
description: 로컬 PDF·DOCX·XLSX·HTML·Markdown에서 질문의 답과 근거 줄을 찾는다. 조사 보고서 저장 후 원본 보관과 이미지와 음성을 포함한 로컬 파일의 Markdown 변환에도 사용한다.
---

사진/이미지/스크린샷 또는 문서 파일을 Markdown으로 변환할 때 `prepare_documents` (OpenCode는 `tokensaver_docs_prepare`, CLI는 `prepare INPUT`)를 먼저 사용한다. HTML/HTM, DOCX, PDF, XLSX 및 지원되는 이미지·오디오 파일은 기본적으로 원본 파일과 같은 폴더에 Markdown을 저장하고, 추출·복사한 이미지는 해당 폴더의 `images/`에 저장한다. 폴더를 입력하면 각 원본 파일의 상대 경로를 유지해 같은 폴더 트리에 저장한다. 출력 디렉터리를 명시한 경우에만 그 위치를 따른다. 출력 옵션은 디렉터리다. 프로젝트의 `docs/`는 Agents가 조사·바이브 코딩 중 참고 문서를 보관하는 별도 경로이며, 변환 결과의 기본 저장 폴더가 아니다. 첫 실행에 모드나 모델을 묻지 않고, 변환 결과와 이미지 설명 상태를 전달한다. 사용자가 설정을 바꿔 달라고 할 때 모델과 이미지 처리 방식을 설정한다. 외부 분석은 대상 서비스에 대한 전송 권한을 확인한 뒤 실행한다.

조사 보고서 저장 요청에서는 실제로 작성한 파일과 확보한 출처 파일만 `capture_research` (OpenCode는 `tokensaver_docs_capture_research`, CLI는 `knowledge capture PROJECT REPORT [SOURCE ...]`)로 등록한다. 출처 URL은 보고서에 남긴다. 이전 조사에는 `search_research`, 문서 질문에는 `context_documents`를 사용해 근거와 줄 번호를 인용한다.

Codex 같은 대화에서 명시한 최대 4개 문서에 대한 후속 질문은 최근 보관 버전을 최대 24시간 재사용한다. 파일명을 되묻지 말고 자연스러운 후속 질문을 처리한다. 새 대화는 세션 상태를 상속하지 않으므로 `knowledge search`로 보관 자료를 다시 찾는다. OpenCode 같은 대화에서는 이전 source 연결을 사용해 `context_documents`로 새 쟁점을 검색하고, 새 대화는 `search_research` 또는 `knowledge search`로 검색한다.

요약 범위를 구분한다. 특정 조항만 요약할 때는 그 조항의 검색어를 사용한다. 문서 전체 요약은 섹션별 근거를 확인하고, 결과가 잘렸으면 표시된 다음 줄부터 제한된 읽기를 이어가서 전체 범위를 확인한다. 부분 근거만으로 전체 요약이라고 말하지 않는다. 전체 요약 근거를 별도 읽기 모델로 다시 좁히지 않는다.

TokenSaver 문서 도구나 runtime이 실패하면 정확한 오류를 알리고 중단한다. 원본 파일이나 첨부를 일반 파일 읽기·검색 도구로 직접 여는 fallback은 하지 않는다. 이는 원본 보관과 제한된 근거 재사용을 우회해 전체 문서를 다시 보낼 수 있다. runtime 문제가 해결된 뒤 재시도하거나 사용자가 직접 읽기를 요청한 경우에만 진행한다.

모델이 이미지를 지원하지 않으면 모델 변경 또는 `image_mode=save-path`로 이미지 파일을 저장하고 [이미지]와 경로만 표시하는 선택을 제공한다.
