# ⛳ 파크골프 초간단 스코어 — 안드로이드(Capacitor) 패키지 · 비개발자용 가이드

어르신도 한 손으로 쓰는 **왕 큰 글씨 4인 파크골프 스코어카드**에
**최대 1,000명 대회 명단(엑셀 업로드)·조 편성 자동 뽑기·본체 TV 전광판 연동**까지 담아
**Google Play 스토어에 등록할 수 있는 안드로이드 앱 프로젝트**로 포장한 패키지입니다.

> 기존 「파크골프의 모든 것」(`mangrove2079/parkgolf-all-in-one`, `com.khslab.parkgolf`)과는
> **완전히 독립된 별도 앱·별도 저장소**입니다. 기존 저장소는 건드리지 않습니다.

- **앱 이름**: 파크골프 초간단 스코어
- **패키지명(appId)**: `com.khslab.parkgolfscore`
- **운영자**: 국민건강안전연구소 (KHS_LAB)
- **버전**: 1.0.0 (`versionCode 1`) · 웹앱 **v3.1** (2026-12-24 — 전국 575곳 구장 · ✏️ 직접 입력 · 📝 대회 명단 세로 스코어표 · 🎯 홀별 심판 패드 병합 전송)
- **만든 날짜**: 2026-12-24
- **디자인**: 딥에메랄드 `#0B3D2E` · 골드 `#D4AF37` · 크림 `#F8F4E8` / 3D 에메랄드·골드 전용 아이콘

---

## 0. 패키지 구성

```
parkgolf-simple-score-android/
├── README-KO.md                  ← 지금 이 문서 (따라 하기 가이드)
├── PRIVACY-POLICY-TEMPLATE.md    ← Play Console 제출용 개인정보처리방침 초안
├── package.json                  ← Capacitor 의존성·명령어
├── package-lock.json             ← 고정 버전 (Capacitor 6.2.4 · Filesystem/Share 6.0.4)
├── capacitor.config.json         ← 앱 ID·이름·웹 폴더 설정
├── .gitignore                    ← 서명키(keystore)·android/ 등 제외
├── .github/
│   └── workflows/
│       └── android-build.yml     ← GitHub Actions 자동 빌드 (Android Studio 없이 APK!)
├── www/                          ← 실제 앱 화면 (웹 자산)
│   ├── index.html                ← 「파크골프 초간단 스코어」 단일 HTML (외부 링크·CDN 0개)
│   ├── manifest.json             ← PWA 매니페스트
│   ├── sw.js                     ← 오프라인 캐시 서비스워커 (선택: 정적 웹 호스팅용)
│   ├── icon-512.png / icon-192.png / icon-maskable-512.png
├── resources/
│   ├── icon.png                  ← 1024×1024 앱 아이콘 원본 (3D 에메랄드·골드 '− 3 +' 타일 + 골프공)
│   ├── icon-foreground.png       ← 적응형 아이콘 전경 (투명 배경, 엠블럼만)
│   └── icon-background.png       ← 적응형 아이콘 배경 (딥에메랄드 그라데이션 + 딤플)
└── scripts/
    ├── make-icons.py             ← 아이콘 다시 만들 때 (선택)
    ├── patch-android-manifest.py ← 인터넷 권한 자동 반영
    └── verify-package.py         ← 패키지 자동 점검 (선택)
```

---

## 1. 앱 기능 한눈에

### 하단 딱 3탭 — 어르신 최우선 왕 큰 글씨 · 초단순 UI
1. **📝 스코어** (앱을 열면 바로 이 화면!)
   - 4인 스코어카드 · 홀별 **`−` / `+` 버튼식 타수 조절** (키보드 안 뜸, 한 손 터치 50×54px)
   - 홀마다 **`모두 Par`** 원터치 버튼 → 대부분 홀을 한 번에 채우고 버디·보기만 살짝 조절
   - **대표 6개 구장** 실측 홀별 Par·거리 자동입력
     (목포 부주산 27홀 · 구미 고아 36홀 · 밀양 45홀 · 이천 장호원 18홀 · 광주 북구 36홀 · 세종 금강 36홀, 22코스, 9/18/27/36홀 선택) → **`실측 Par 자동 적용`** 배지
   - **🏞️ 구장 고르기 (전국 야외 파크골프장 575곳)** — 대한파크골프협회 공개 목록 그대로
     - **지역 선택**(전체 + 17개 시·도) + **검색**(구장 이름·주소의 시·군·구 이름, 띄어쓰기 무시) + **구장명 ㄱㄴㄷ 순** 정렬(괄호 주소를 띄운 이름 기준) · 50곳씩 `더 보기`
     - 실측 Par가 없는 구장은 KPGA 표준 9홀(`3·4·3·4·3·5·3·4·4 = 33`)으로 자동입력 + **`표준 Par(33) 적용 · 필요 시 직접 수정`** 배지 (홀 카드의 `Par N ✎`를 눌러 3→4→5로 수정)
     - **없는 실측 Par를 지어내지 않음** — 실측 데이터가 있는 6개 구장만 실측 배지
   - **✏️ 직접 입력** — 구장 선택 영역에 버튼 하나로: ① 구장 이름 ② 홀 수(9/18/27/36) ③ 홀별 Par(3/4/5 원탭 토글)
     - 전국 목록에 없는 작은 구장·신설 구장·사설 구장도 그대로 기록 (기록 · CSV · 공유 텍스트 · 인증샷 PNG · JSON 백업에 저장)
   - **버디/파/보기/더블보기 자동 색상** + 라벨(홀인원!·알바트로스·이글·버디·파·보기·더블보기)
   - **진행 홀 기준 Par 대비(±) 실시간 순위** (동점은 같은 순위)
   - **🎲 티샷 순서 뽑기(오너)** · **💬 카톡 공유** · **📸 1080×1350 인증샷 PNG** · **📄 CSV 저장** · **💾 기록 저장** · **📡 전광판 전송**
2. **🏆 명단·전광판** (최대 **1,000명**)
   - **전용 엑셀(CSV) 양식 다운로드** — `khslab-parkgolf-1000-template.csv` (UTF-8 BOM, `번호,이름,소속클럽,조지정(선택)` + 예시 5줄)
   - **엑셀/CSV 파일 불러오기**(`.csv,.tsv,.txt`) — UTF-8/EUC-KR 자동 인식, 헤더 자동 건너뛰기,
     **파일을 고르는 순간 확인 버튼 없이 즉시 자동 등록** (`✓ 1000명 자동 등록 완료!`, 1,000명 약 30ms)
   - **엑셀에서 복사 → 붙여넣기** 자동 인식 (탭·쉼표·따옴표 처리)
   - 50명씩 **페이지네이션**(1,000명 = 20쪽) → 저사양 폰에서도 버벅임 0, 검색 지원
   - **🎲 조 편성 자동 뽑기**(3명씩/4명씩 무작위) · **결과 CSV 저장** · **카톡 공유**
     - 엑셀 `조지정` 열에 적은 사람은 그 조에 먼저 배치하고 남은 자리를 무작위로 채움
     - 한 번 뽑은 결과는 다시 뽑으면 새로 섞임(조지정만 고정)
   - **📝 대회 명단 세로 스코어표 (v3)** — 엑셀로 올린 선수 전원(5~1,000명)의 이름이 세로로 나열되는 대회 스코어카드
     - ① 조 필터 칩(`전체` · 실제 조 이름 `1조·2조…` · `미배정`) ② `🔍 이름 · 클럽 검색` ③ 실시간 배지 `N명 입력됨`
     - ④ 20명씩 페이지(`◀ 이전` / `N / M쪽` / `다음 ▶`) · 각 행에 `번호 · 이름 · 소속클럽 · 조 배지 · 총타수 · N/M홀 · 파 대비 +1 · 홀별 입력 ▾`
     - `홀별 입력 ▾`을 펼치면 `1H ~ NH` 각 칸에 **큰 `−` / 값 / `+` 버튼 + `파3`** 표시 → 총타수 · 진행 홀 · 파 대비 자동 계산 (`접기 ▴`)
     - 현재 선택한 구장·홀 수(9/18/27/36)·Par(실측/표준/직접 입력) 기준 자동 계산, 입력은 `localStorage` **`pg_roster_scores`** 에 자동 저장(새로고침 후 유지)
     - **📡 입력된 선수 전체 → TV 전광판 전송** — 연결된 6자리 대회방 코드(예: `BGAVQQ`)로 `tournament_scores` 에 일괄 upsert
       (`holes_json:{ v:1, holes:[{no,par,strokes,course,hole}], holes_done, played_par, total_par, room_holes }`, `room_code,player_name` 기준 · `holes_json` 컬럼이 없으면 자동으로 빼고 재전송 · 200행씩 배치)
     - **📊 대회 성적 CSV 저장**(3단 네이티브 내보내기) · **🏅 순위 보기(전체 순위 / 조별 순위)**
   - **🎯 담당 홀 고정(심판 패드 모드) · 홀별 심판 패드 병합 전송 (v3.1)**
     - 드롭다운: `전체 홀 보기` / `1홀` / `2홀` … `NH` — `1홀`을 고르면 **모든 선수 행에 `1홀 −/+` 입력칸만 왕 크게(68×62px)** 세로로 나열
     - 필터 3종: **조 필터 칩** + **코스 필터(`전체 코스`·`A코스`·`B코스`…)** + **🎯 담당 홀 고정**
     - **병합(Merge) 전송**: 보내기 전에 서버의 `(room_code, player_name)` 기존 `holes_json`을 먼저 GET → **이번 패드에 입력된 홀(`strokes > 0`)만 갱신**하고 **다른 패드가 먼저 입력한 홀은 100% 보존** → `total_strokes`·`holes_done`·`played_par` 재계산 → `room_code,player_name` 기준 upsert
     - upsert가 실패하면 **GET → 기존 행은 `PATCH`(id) · 신규 행은 `POST`** 폴백으로 100% 저장 · 실패 시 **실제 HTTP 상태·코드·서버 메시지를 그대로 표시**
     - **🔄 방 불러오기 = 명단 자동 공유**: 어떤 패드든 6자리 방 코드로 `방 불러오기`를 누르면 그 방의 등록 선수(이름·`group_name`·기존 `holes_json`)를 명단·세로 스코어표에 **자동으로 채움** (엑셀 9대 반복 업로드 불필요)
     - **📤 방 명단 올리기(초기 0타 등록)**: 방장이 엑셀 명단(36~1,000명)을 올린 뒤 버튼 한 번 → 점수가 없어도 이름·조를 `tournament_scores`(`total_strokes: 0, holes_done: 0`)에 먼저 등록 (이미 점수가 있는 선수는 건너뛰어 점수 보존)
   - **본체 TV 전광판 연동**: 6자리 방 코드로 본체 「파크골프의 모든 것」의
     `https://mangrove2079.github.io/parkgolf-all-in-one/scoreboard.html?code=XXXXXX` 전광판에
     **입력된 선수 전체**와 스코어카드 4인 점수를 그대로 전송 (같은 Supabase `tournament_rooms`·`tournament_scores` 스키마 · 본체 v18.1 payload 와 100% 동일, 방 이름·코드 옆 `N명 입력됨` 표시)
3. **📊 기록**
   - 저장된 라운딩 목록(순위·홀별 스코어 표 펼치기·불러오기·삭제)
   - 개인 통계: **총 라운딩 · 9홀 평균 · 베스트(9홀 환산) · 최다 방문 구장** (기준 선수 1~4번 선택)
   - **JSON 백업/복원** — `pgs_*` 키 전체를 파일 하나로 (폰 바꿔도 영구 보관)
   - **`가+` 큰 글씨 토글** (헤더 오른쪽 · 기본 본문 17px → 큰 글씨 20px)
   - **본체 「파크골프의 모든 것」 안내 카드** (구장 903곳 · 자격증 900문항 · 3D 게임 · 플레이스토어/웹 링크)

---

## 2. ⚠️ 안드로이드 WebView 파일 내보내기 — 3단 안전망 (중요)

실제 안드로이드 Capacitor WebView에서는 웹의 `blob:` + `<a download>` 가 **아무 일도 일어나지 않습니다.**
그래서 **모든 파일 내보내기**(전용 엑셀 CSV 양식 · 조 편성 결과 CSV · 스코어카드 CSV · 대회 성적 CSV · JSON 백업 · 인증샷 PNG)는
아래 3단으로 동작합니다.

| 순서 | 환경 | 동작 |
|---|---|---|
| 1 | **안드로이드 앱 (Capacitor)** | `Filesystem.writeFile(CACHE, utf8)` → `Share.share({ files:[uri] })` **네이티브 공유 시트**가 열려 **저장 · 카톡 · 내 파일**을 실제로 고를 수 있음. 인증샷 PNG는 `encoding` 미지정(기본 base64)으로 원본 그대로 기록 |
| 2 | **일반 웹 브라우저** | 기존 `<a download>` (Blob) 다운로드 |
| 3 | **둘 다 막히면** | **선택형 텍스트 복사창**(전체 복사 버튼 + 내용 textarea)으로 폴백 — 절대 조용히 실패하지 않음 |

- 카톡 공유(텍스트)도 `Capacitor Share → navigator.share → 클립보드 복사 → 복사창` 순서.
- 이 동작은 `www/index.html` 안에 들어 있으며, jsdom 테스트로 세 경로를 모두 검증했습니다.
- 이 패키지에는 **`@capacitor/filesystem` ^6.0.2 · `@capacitor/share` ^6.0.2** 가 포함되어 있습니다.
  (`package-lock.json` 고정: 6.0.4)

---

## 3. GitHub Actions로 APK 만들기 (Android Studio 없이)

> 이 zip은 로컬 파일이라 자동으로 git push 하지 않습니다. 아래처럼 **새 저장소**를 하나 만들어 올리면 됩니다.

1. GitHub에서 **새 저장소(New repository)** 생성 — 예: `parkgolf-simple-score` (Public 권장)
2. 이 폴더(`parkgolf-simple-score-android`) **안의 파일 전체**를 그 저장소 루트에 업로드
   (GitHub 웹 → **Add file → Upload files** → 폴더째 드래그, 또는 GitHub Desktop)
   - `.github/workflows/android-build.yml` 이 루트 기준 `.github/…` 위치에 있어야 합니다.
3. 저장소 **Actions** 탭 → **Android Debug APK Build** → **Run workflow**
   (main 브랜치에 push 하면 자동 실행되기도 함)
4. 약 3~6분 뒤 완료 → 실행 결과 페이지 맨 아래 **Artifacts** →
   `parkgolf-simple-score-debug-apk` 다운로드 → 압축 풀면 `app-debug.apk`
5. 폰으로 옮겨 설치 (알 수 없는 앱 설치 허용 필요)
   - Debug APK는 빌드마다 임시 서명이 새로 생겨 **이전 버전을 지우고 설치**해야 합니다.
   - 정식 출시용 `bundleRelease`(`.aab`)는 Play Console 업로드용 서명 키가 따로 필요합니다.

워크플로 구성: 체크아웃 → Node 20 → JDK 17 → Android SDK 34 → `npm install` → `npx cap add android`
→ 전용 아이콘 반영(`capacitor-assets generate --android`) → 인터넷 권한 패치 → `npx cap sync android`
→ `./gradlew assembleDebug` → APK 아티팩트 업로드.

---

## 4. Play Console 등록 정보 (초안)

| 항목 | 값 |
|---|---|
| 앱 이름 | 파크골프 초간단 스코어 |
| 패키지명 | `com.khslab.parkgolfscore` |
| 버전 | `1.0.0` (versionCode 1) |
| 카테고리 | 스포츠 |
| 개인정보처리방침 URL | `PRIVACY-POLICY-TEMPLATE.md` 를 GitHub Pages 등 HTTPS 주소에 공개 |
| 데이터 보안 | 기기 내 저장만(수집 아님) · **선택적으로** 대회방 코드 입력 시 선수 이름·타수·조가 공개 서버(Supabase)에 전송됨을 고지 |
| 권한 | **인터넷(INTERNET)만** — 위치·카메라·연락처·저장소 권한 없음 |
| 광고 | 없음 |

---

## 5. 데이터 · 서버

- 모든 기록·명단·설정은 기기 안 `localStorage` 의 **`pgs_*`** 키에만 저장됩니다.
  (`pgs_state`, `pgs_records`, `pgs_roster`, `pgs_settings`, `pgs_room`)
- JSON 백업 파일에는 `pgs_*` 키 전체가 담기고, 복원하면 즉시 화면에 반영됩니다.
- **TV 전광판 연동은 선택 기능**입니다. 방 코드를 넣고 `📡 전광판 전송`을 누를 때만
  공개(publishable) 키로 Supabase `tournament_rooms` / `tournament_scores` 에 접속합니다.
  - Supabase URL: `https://jkpmnczmtgznkpdmziun.supabase.co` (본체 앱과 같은 공개 프로젝트)
  - 비밀 키(service_role 등)는 **어디에도 없습니다** — publishable 키만 사용.
- 명단 파일은 서버로 올리지 않고 **브라우저/기기 안에서만** 읽습니다. (최대 1,000명)

---

## 6. 테스트 결과 (제작 시 검증)

| 검증 | 결과 |
|---|---|
| `node --check` 문법 | 통과 |
| jsdom 기능 테스트 | **280 / 280 PASS** — 1,000명 CSV 정확도·성능, 헤더 자동 건너뛰기, EUC-KR 폴백, 6개 구장 Par·거리, `+/-`·순위, 조 편성, JSON 백업/복원, Supabase 모킹, 내보내기 3단(네이티브/웹/복사창) |
| headless Chrome 390×844 실브라우저 | **60 / 60 PASS**, JS 오류 0건, 가로 넘침 0, 실제 파일 다운로드 5종 확인 |
| 패키지 자체 점검 | `python3 scripts/verify-package.py` |

---

## 7. 자주 겪는 일

- **앱 아이콘이 기본 Capacitor 아이콘으로 보여요** → 워크플로의 7단계(`capacitor-assets generate`)가 실패했을 수 있습니다. Actions 로그에서 7단계를 확인하고, 로컬에서 `npx capacitor-assets generate --android` 를 실행해 보세요. (`resources/icon.png` 등이 원본)
- **엑셀에서 저장한 CSV가 글자 깨짐** → UTF-8/EUC-KR 모두 자동 인식하니 그대로 올리면 됩니다. 한글 엑셀 기본 저장(CSV UTF-8 또는 CSV(쉼표로 분리)) 둘 다 OK.
- **명단을 다시 올리면?** → 기존 명단은 새 명단으로 **교체**됩니다. (중복 방지)
- **조를 일부만 미리 정하고 싶어요** → 양식의 `조지정(선택)` 열에 `1조` 처럼 적어 두면 그 사람들은 그 조에 먼저 배치되고 남은 자리를 무작위로 채웁니다.
- **TV 전광판에 안 떠요** → ① 방 코드가 맞는지(대회방이 먼저 만들어져 있어야 함) ② `📡 전광판 전송`을 눌렀는지 ③ 구장 Wi-Fi/데이터 연결 확인.
- **기록을 다른 폰으로 옮기고 싶어요** → 기록 탭 → `⬇ JSON 백업 저장` → 새 폰에서 `⬆ JSON 복원`.

---

## 8. 만든 사람 · 문의

국민건강안전연구소 (KHS_LAB) · 문의: ojykk00@gmail.com
