# 엘드리치 호러 카드 클럭+ (한국어판)

[Eldritch Horror Card Clerk+](https://github.com/metapone/eldritch-horror-card-clerk-plus)의 한국어 번역 버전입니다.  
원본 영문 데이터(`js/data_*.js`)와 번역 사전(`js/i18n_kr.js`)을 분리해 두어, 용어집 스프레드시트만 수정하면 전체 웹앱에 바로 재반영할 수 있습니다.

## 주요 기능
- 모든 고대의 존재 프리셋이 포함된 신화 덱 빌더(일반/고급 구성 모드, 박스에서 뽑기)
- 이름(한글·영문 동시 검색), 특성(AND/OR), 비용 필터를 지원하는 덱·괴물 뽑기
- 덱 섞기, 뽑은 카드 되돌리기, 대럴 시몬스 상단 5장 재배열
- 뽑은 카드 기록 및 브라우저 자동 세션 저장(`localStorage`)

## 용어집 수정 후 다시 반영하는 방법

1. 구글 스프레드시트 **`엘드리치 호러 Card Clerk+ 번역 용어집`**에서 수정할 항목의 **`확정 번역(수정란)`** 열에 원하는 표현을 입력합니다.
   - `확정 번역(수정란)`이 비어 있으면 `한글 번역(초안)`이 적용됩니다.
2. 스프레드시트 상단 메뉴에서 **`파일 → 다운로드 → Microsoft Excel (.xlsx)`**로 내려받아 이 저장소의 `glossary/` 폴더에 덮어씁니다.
   - 시트별 `.csv` 파일 5개를 `glossary/` 폴더에 넣어도 동일하게 인식됩니다.
3. 아래 중 편한 방법으로 변환 스크립트를 실행합니다. (Python 3 표준 라이브러리만 사용하므로 별도 패키지 설치가 필요 없습니다.)
   - **Windows:** `tools/update_glossary.bat` 더블클릭
   - **터미널/VS Code:**
     ```bash
     python tools/update_glossary.py
     ```
4. 스크립트가 `js/i18n_kr.js` 파일을 자동 갱신하고, 원본 데이터 대비 누락·중복 여부를 검사해 출력합니다.
5. 변경된 `js/i18n_kr.js`(및 `glossary/` 스냅샷)를 GitHub에 커밋·푸시하면 GitHub Pages에 바로 반영됩니다.

## 구조 설명
- `js/data_*.js`: 원본 영문 카드·특성·신화 데이터(내부 키·색상·세이브 호환을 위해 원문 유지)
- `js/i18n_kr.js`: 용어집에서 자동 생성되는 한국어 번역 사전 (총 863개 항목)
- `js/i18n.js`: 화면 표시 및 검색 시 번역 사전을 적용하는 헬퍼 모듈
- `glossary/`: 용어집 `.xlsx` 스냅샷 저장 폴더
- `tools/update_glossary.py`, `tools/update_glossary.bat`: 용어집 → `js/i18n_kr.js` 자동 변환 도구
