# Mochi Briefing (`@mochi_briefing`) 운영 규칙

이 저장소는 인스타그램 `@mochi_briefing`의 심층 리포트(GitHub Pages)와
**프로필 링크 허브(`index.html`) + 스토리 링크 스티커** 운영에 사용하는 `latest_reports.json`을 관리한다.
사용자가 새 브리핑 발행·리포트 추가·JSON 갱신·인스타 캡션 작성을 요청하면 아래 규칙을 순서대로 따른다.

## 1. 기본 경로 및 고정 정보
- 저장소: `kys4221/mochi-reports` (기본 브랜치: `main`)
- 프로필 링크 허브 URL (GitHub Pages): `https://kys4221.github.io/mochi-reports/`
- 리포트 폴더: `reports/`
- HTML 파일명 규칙: `reports/YYYY-MM-DD-am-1.html`, `reports/YYYY-MM-DD-am-2.html`, `reports/YYYY-MM-DD-pm-1.html`, `reports/YYYY-MM-DD-pm-2.html`
- 회차(`by_slot`) 키 규칙: `YYYY-MM-DD-am` 또는 `YYYY-MM-DD-pm` (KST 기준)
- 아카이브 고정 값:
  - `title`: `"📂 지난 브리핑 모아보기"`
  - `url`: `"https://kys4221.github.io/mochi-reports/"`
- 운영 방식: 별도 DM·대댓글 자동화 없이, **프로필 링크 허브(`index.html`)**에 최신 회차를 최상단 노출하고 **스토리 링크 스티커**로 당회차 리포트를 안내한다.
  - 스토리 링크 스티커 참고 문구: 오전 `오늘 오전 리포트 바로 보기` / 오후 `오늘 오후 리포트 바로 보기`

## 2. 절대 지키기 (안전·보안)
1. **기존 데이터 보존:** 이전 날짜의 `reports/*.html`, `index.html`, 기존 `by_slot` 항목, 기존 `by_media` 항목은 사용자 명시 지시 없이 삭제·덮어쓰기하지 않는다. *(참고: `privacy.html`은 Meta 앱 검수 중단으로 삭제 완료)*
2. **시크릿 차단:** `.env`, API 키, 액세스 토큰, 비밀번호 등 민감 정보는 절대 생성·커밋·푸시하지 않는다.
3. **작업 전 원격 동기화:** 파일을 수정·커밋하기 전에 반드시 `git status` 확인 후 `git pull --rebase origin main`을 실행해 원격 편집분과 충돌을 방지한다. (로컬에 미커밋 변경이 있으면 임의로 버리지 말고 사용자에게 먼저 보고한다.)
4. **기존 구조 존중:** `latest_reports.json`과 `reports_index.json`을 갱신할 때는 반드시 현재 파일의 실제 스키마를 유지한 채 부분 병합한다. `index.html`은 `./latest_reports.json`을 동적으로 읽으므로 일반 발행 시 덮어쓰지 않는다.
5. **사실 확인:** 사용자가 제공한 기사·수치·출처만 사용한다. 슬라이드 간 수치 불일치가 보이거나 파일명과 주제가 어긋나면 푸시 전에 사용자에게 알려 확인받는다.

## 3. 새 브리핑 발행 표준 절차
사용자가 새 회차 자료(예: `2026-12-29 오후`)를 주면 아래 순서를 따른다.

1. **동기화:** `git status` → `git pull --rebase origin main` 실행.
2. **HTML 생성/저장:** `reports/YYYY-MM-DD-{am|pm}-1.html`, `-2.html` 두 파일을 생성(또는 배치)한다.
   - 모바일 인스타 인앱 브라우저에서 읽기 편하도록 반응형(`viewport` 메타 태그), UTF-8, 깔끔한 여백과 본문 대비를 유지한다.
   - 기존 `reports/` 폴더의 최신 HTML 디자인 스타일이 있으면 그 톤과 구조를 따른다.
3. **아카이브 메타 반영(해당 시):** `reports_index.json`이 존재하면 현재 스키마를 유지한 채 최신 회차 2건을 상단에 병합한다. (프로필 링크 허브 `index.html`은 `latest_reports.json`을 실시간으로 불러오므로 덮어쓰지 않는다.)
4. **`latest_reports.json` 부분 병합 갱신 (기존 `archive`·`by_slot`·`by_media` 보존):**
   - `updated_at`: 현재 KST ISO-8601 시각 (예: `"2026-12-29T18:30:00+09:00"`)
   - `archive`: 고정 값 유지
   - `reports`: 이번 회차 리포트 2개 + `archive` 1개 (총 3개)
   - `by_slot["YYYY-MM-DD-{am|pm}"]` 추가:
     - `label`: `"M월 D일 오전 브리핑"` 또는 `"M월 D일 오후 브리핑"`
     - `keywords`: 다른 회차와 겹치지 않는 고유 단어 3~5개 (단순 `"오늘"`, `"경제"`, `"환율"`, `"뉴스"` 같은 범용어 단독 사용 금지)
     - `public_reply`: 회차 주제가 담긴 친근한 한 줄 안내 문구 (예: `"댓글 감사해요! 29일 오후 브리핑(주제1·주제2) 심층 리포트는 프로필 링크 맨 위에 올려뒀어요 ✨"`)
     - `reports`: 이번 회차 리포트 2개
   - `by_media`: 기존 값 유지.
5. **URL 및 버튼 제목 규격 검증 (Windows UTF-8):**
   - 모든 URL은 `https://`로 시작하고 앞뒤 공백, 줄바꿈(`\n`), 마크다운 괄호(`[`, `]`, `(`, `)`)가 없어야 한다.
   - 모든 버튼 `title`은 이모지 포함 `Array.from()` 길이 19자 이하 **그리고** UTF-16 길이 20자 이하로 맞춘다. (참고: `1️⃣`, `2️⃣`는 각각 3글자로 계산됨)
   - `PYTHONUTF8=1 python scripts/check_reports.py --root .`를 실행해 `ERROR`가 0건인지 확인한다.
6. **커밋 및 푸시:**
   - `git diff --stat`과 `git status`로 변경 파일(새 HTML 2개, `latest_reports.json`, 필요 시 `reports_index.json` 등)만 포함됐는지 확인한다.
   - 커밋 메시지 예: `chore: add YYYY-MM-DD {am|pm} briefing reports`
   - `git add` 대상 파일을 명시적으로 지정해 커밋한 뒤 `git push origin main`을 실행한다. (`git add .` / `git add -A` 지양)
7. **배포 및 스토리 스티커 안내:**
   - GitHub Pages 반영(1~2분) 후 확인할 주소 3개(프로필 링크 허브 `https://kys4221.github.io/mochi-reports/`, 새 HTML 1·2번)와 스토리 링크 스티커 문구를 출력한다.

## 4. 인스타 노출 안내 문구 표준
- **피드 캡션 하단:**
  ```text
  오늘 뉴스에 다 못 담은 배경·수치·체크포인트는
  프로필 링크 [모찌 브리핑 심층 리포트]에 정리해 뒀어요.
  방금 올린 회차가 맨 위에 떠요!
  ```
- **카드뉴스 마지막 장 한 줄 안내:**
  `전체 심층 리포트는 프로필 링크에서 바로 보기 →`
- **스토리 링크 스티커 참고 텍스트:**
  - 오전용: `오늘 오전 리포트 바로 보기`
  - 오후용: `오늘 오후 리포트 바로 보기`

## 5. `latest_reports.json` 항목 템플릿
```json
"2026-12-29-pm": {
  "label": "12월 29일 오후 브리핑",
  "keywords": ["고유키워드1", "고유키워드2", "고유키워드3"],
  "public_reply": "댓글 감사해요! 29일 오후 브리핑(주제1·주제2) 심층 리포트는 프로필 링크 맨 위에 올려뒀어요 ✨",
  "reports": [
    {
      "title": "1️⃣ 짧은 제목",
      "url": "https://kys4221.github.io/mochi-reports/reports/2026-12-29-pm-1.html"
    },
    {
      "title": "2️⃣ 짧은 제목",
      "url": "https://kys4221.github.io/mochi-reports/reports/2026-12-29-pm-2.html"
    }
  ]
}
```
