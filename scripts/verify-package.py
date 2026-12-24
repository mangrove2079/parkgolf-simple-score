#!/usr/bin/env python3
"""「파크스코어 · 파크골프 초간단 스코어」 안드로이드 패키지 자동 점검 스크립트.

검사 항목:
  1. 필수 파일 존재
  2. JSON 파싱 + package.json ↔ package-lock.json 정합성 (Capacitor 6.2.4 · Filesystem · Share)
  3. capacitor.config.json — appId com.khslab.parkgolfscore · appName 파크스코어(폰 런처 이름)
  4. www/index.html — 단일 HTML · 외부 자원 0 · 핵심 기능 문자열 · v3.1 브랜딩(헤더·title·apple title) · 비밀 키 0 · 중복 id 0 · JS 문법(node --check)
  5. 아이콘 PNG 해상도 (resources 1024, www 512/192/maskable)
  6. GitHub Actions 워크플로 필수 단계 포함
  7. scripts/make-icons.py · patch-android-manifest.py(런처 이름 파크스코어 패치) 검사

실행: python3 scripts/verify-package.py
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import struct
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ERRORS = []
PASSES = []


def ok(msg):
    PASSES.append(msg)
    print("  [OK] " + msg)


def fail(msg):
    ERRORS.append(msg)
    print("  [FAIL] " + msg)


def check_file(rel):
    if (ROOT / rel).exists():
        ok(f"파일 존재: {rel}")
    else:
        fail(f"파일 없음: {rel}")


def png_size(path: Path):
    with open(path, "rb") as f:
        data = f.read(24)
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    w, h = struct.unpack(">II", data[16:24])
    return w, h


def main():
    print("== 1. 필수 파일 존재 ==")
    for rel in [
        "README-KO.md", "PRIVACY-POLICY-TEMPLATE.md", "package.json", "package-lock.json",
        "capacitor.config.json", ".gitignore", ".github/workflows/android-build.yml",
        "www/index.html", "www/manifest.json", "www/sw.js",
        "www/icon-192.png", "www/icon-512.png", "www/icon-maskable-512.png",
        "resources/icon.png", "resources/icon-foreground.png", "resources/icon-background.png",
        "scripts/make-icons.py", "scripts/patch-android-manifest.py", "scripts/verify-package.py",
    ]:
        check_file(rel)

    print("== 2. JSON 파싱 · 의존성 정합성 ==")
    manifest = cfg = pkg = lock = None
    try:
        manifest = json.loads((ROOT / "www/manifest.json").read_text(encoding="utf-8"))
        ok("www/manifest.json JSON 파싱 성공")
    except Exception as e:
        fail(f"www/manifest.json 파싱 실패: {e}")
    try:
        cfg = json.loads((ROOT / "capacitor.config.json").read_text(encoding="utf-8"))
        ok("capacitor.config.json JSON 파싱 성공")
    except Exception as e:
        fail(f"capacitor.config.json 파싱 실패: {e}")
    try:
        pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        ok("package.json JSON 파싱 성공")
    except Exception as e:
        fail(f"package.json 파싱 실패: {e}")
    try:
        lock = json.loads((ROOT / "package-lock.json").read_text(encoding="utf-8"))
        ok("package-lock.json JSON 파싱 성공")
    except Exception as e:
        fail(f"package-lock.json 파싱 실패: {e}")

    if pkg:
        deps = pkg.get("dependencies", {})
        for k, v in [("@capacitor/android", "^6.2.4"), ("@capacitor/core", "^6.2.4"),
                     ("@capacitor/filesystem", "^6.0.2"), ("@capacitor/share", "^6.0.2")]:
            if deps.get(k) == v:
                ok(f"의존성 {k} {v}")
            else:
                fail(f"의존성 {k} = {deps.get(k)!r} (기대 {v!r})")
        if deps.get("@capacitor/geolocation") is None:
            ok("불필요한 geolocation 플러그인 없음(위치 권한 불필요)")
        else:
            fail("geolocation 의존성이 남아 있음")
        if pkg.get("name") == "parkgolf-simple-score":
            ok("package.json name = parkgolf-simple-score")
        else:
            fail(f"package.json name = {pkg.get('name')!r}")
    if pkg and lock:
        root_pk = lock.get("packages", {}).get("", {})
        same = (lock.get("name") == pkg.get("name") and root_pk.get("name") == pkg.get("name")
                and root_pk.get("dependencies") == pkg.get("dependencies")
                and root_pk.get("devDependencies") == pkg.get("devDependencies"))
        if same:
            ok("package-lock.json 루트가 package.json 과 일치")
        else:
            fail("package-lock.json 루트 불일치")
        for k in ["@capacitor/android", "@capacitor/core", "@capacitor/filesystem", "@capacitor/share", "@capacitor/cli", "@capacitor/assets"]:
            entry = lock.get("packages", {}).get("node_modules/" + k)
            if entry and entry.get("version"):
                ok(f"lock 고정 버전: {k} {entry['version']}")
            else:
                fail(f"lock 에 {k} 항목 없음")
        if "node_modules/@capacitor/geolocation" in lock.get("packages", {}):
            fail("lock 에 geolocation 항목이 남아 있음")
        else:
            ok("lock 에 geolocation 항목 없음")

    print("== 3. capacitor.config.json ==")
    if cfg:
        if cfg.get("appId") == "com.khslab.parkgolfscore":
            ok("appId = com.khslab.parkgolfscore")
        else:
            fail(f"appId = {cfg.get('appId')!r}")
        if cfg.get("appName") == "파크스코어":
            ok("appName = 파크스코어 (런처 이름)")
        else:
            fail(f"appName = {cfg.get('appName')!r}")
        if cfg.get("webDir") == "www":
            ok("webDir = www")
        else:
            fail(f"webDir = {cfg.get('webDir')!r}")
    if manifest:
        if manifest.get("name") == "파크스코어 · 파크골프 초간단 스코어":
            ok("manifest name = 파크스코어 · 파크골프 초간단 스코어")
        else:
            fail(f"manifest name = {manifest.get('name')!r}")
        if manifest.get("short_name") == "파크스코어":
            ok("manifest short_name = 파크스코어")
        else:
            fail(f"manifest short_name = {manifest.get('short_name')!r}")

    print("== 4. www/index.html (단일 파일 · 핵심 기능 · 문법) ==")
    html_path = ROOT / "www/index.html"
    if html_path.exists():
        html = html_path.read_text(encoding="utf-8")
        ok(f"index.html 크기 {html_path.stat().st_size:,} bytes")
        if not re.search(r"<script[^>]+src=", html, re.I) and not re.search(r"<link[^>]+stylesheet", html, re.I):
            ok("외부 스크립트·CSS 0개 (단독 실행)")
        else:
            fail("외부 스크립트/CSS 참조 있음")
        if not re.search(r"<img[^>]+src=[\"']http", html, re.I):
            ok("외부 이미지 0개")
        else:
            fail("외부 이미지 참조 있음")
        if "prompt:" not in html.lower():
            ok("prompt: 스킴 없음")
        else:
            fail("prompt: 스킴이 남아 있음")
        must = [
            ("하단 3탭 (스코어·명단·전광판·기록)", 'data-tab="score"' in html and 'data-tab="roster"' in html and 'data-tab="records"' in html),
            ("대표 6개 구장 데이터", all(n in html for n in ["목포 부주산국제 파크골프장", "구미 고아 파크골프장", "밀양 파크골프장", "이천 장호원 파크골프장", "광주 북구 파크골프장", "세종 금강 파크골프장"])),
            ("전국 야외 구장 575곳 DB (VENUE_DB_RAW)", "VENUE_DB_RAW" in html and '"c575"' in html and '전국 ' in html),
            ("구장 고르기(검색·지역·ㄱㄴㄷ)·직접 입력 모드", "venuePickerBtn" in html and "venueSearch" in html and "venueRegion" in html and "customVenueBtn" in html and "function applyCustomVenue" in html and "function filterVenues" in html),
            ("실측/표준 Par 배지", "실측 Par 자동 적용" in html and "표준 Par(33) 적용 · 필요 시 직접 수정" in html and "KPGA 표준 9홀" in html),
            ("최대 1,000명 상수", "MAX_ROSTER = 1000" in html and "PAGE_SIZE = 50" in html),
            ("1,000명 양식 파일명", "khslab-parkgolf-1000-template.csv" in html),
            ("자동 등록 문구", "'명 자동 등록 완료!'" in html),
            ("EUC-KR 폴백", "euc-kr" in html),
            ("조 편성 자동 뽑기", "function drawGroups" in html and "3조" not in html or "normGroup" in html),
            ("1080×1350 인증샷", "canvas.width = 1080" in html and "canvas.height = 1350" in html),
            ("카톡 공유 · 티샷 순서(오너)", "function openOwnerModal" in html and "function shareText" in html),
            ("pgs_* 백업 키", "pgs_state" in html and "pgs_records" in html and "pgs_roster" in html),
            ("Supabase 전광판 호환", "tournament_rooms" in html and "tournament_scores" in html and "scoreboard.html" in html),
            ("Capacitor Filesystem(CACHE·utf8) 내보내기", "directory: 'CACHE'" in html and "encoding: 'utf8'" in html),
            ("Capacitor Share 네이티브 공유", "SH.share({ title: shareTitle" in html and "files: [uri]" in html),
            ("PNG base64 쓰기(encoding 미지정)", "path: filename, data: base64, directory: 'CACHE'" in html),
            ("웹 <a download> 폴백", "a.download = filename" in html),
            ("텍스트 복사창 폴백", "function openCopyModal" in html and "copyFallbackText" in html),
            ("본체 앱 안내 카드", "구장 903곳" in html and "com.khslab.parkgolf" in html),
            ("v3 대회 명단 세로 스코어표(고정 용어·저장 키)", "📝 대회 명단 세로 스코어표" in html and "pg_roster_scores" in html and "입력된 선수 전체 → TV 전광판 전송" in html and "대회 성적 CSV 저장" in html and "이름 · 클럽 검색" in html),
            ("v3 조 필터·20명 페이지·홀별 −/+ 입력", "rsGroupChips" in html and "RS_PAGE_SIZE = 20" in html and "홀별 입력 ▾" in html and "접기 ▴" in html and "rs-step-btn" in html and "미배정" in html),
            ("v3 본체 v18.1 동일 payload(holes_json course·hole·played_par·room_holes)", "played_par" in html and "room_holes" in html and "course: h.course, hole: h.inCourse" in html and "resolution=merge-duplicates,return=representation" in html),
            ("v3 순위 보기(전체·조별) · 방 입력 인원 표시", "openRosterRankModal" in html and "전체 순위" in html and "조별 순위" in html and "roomEnteredCnt" in html and "명 입력됨" in html),
            ("v3.1 심판 패드 모드 · 코스 필터", "🎯 담당 홀 고정 (심판 패드 모드)" in html and "전체 홀 보기" in html and "rsCourseChips" in html and "전체 코스" in html and "rs-pad-box" in html and "rs-step-pad" in html),
            ("v3.1 병합 전송 · GET→PATCH/POST 폴백 · 실제 오류 표시", "function mergeScoreRow" in html and "function fetchRoomScores" in html and "function fallbackSaveTournamentScores" in html and "function scoreErrText" in html and "method: 'PATCH'" in html and "isHolesJsonMissingErr" in html),
            ("v3.1 방 명단 자동 공유", "방 명단 올리기 (초기 0타 등록)" in html and "function registerRosterToRoom" in html and "function syncRosterFromRoom" in html and "room_code: 'eq.' + code" in html),
            ("v3.1 브랜딩: 헤더 · document.title · apple-mobile-web-app-title", "<title>파크스코어 · 파크골프 초간단 스코어</title>" in html and 'name="apple-mobile-web-app-title" content="파크스코어"' in html and 'class="hd-name">⛳ 파크스코어</span>' in html and 'class="hd-sub">파크골프 초간단 스코어</span>' in html),
        ]
        for name, cond in must:
            if cond:
                ok(f"기능: {name}")
            else:
                fail(f"기능 누락: {name}")
        if not re.search(r"service_role|sb_secret", html, re.I):
            ok("비밀 키(service_role·sb_secret) 하드코딩 없음")
        else:
            fail("비밀 키가 하드코딩돼 있음")
        ids = re.findall(r'\bid="([^"]+)"', html)
        dup = [k for k, v in Counter(ids).items() if v > 1]
        if not dup:
            ok(f"HTML id 중복 없음 ({len(ids)}개)")
        else:
            fail(f"HTML id 중복: {dup}")
        # 인라인 스크립트 추출 → node --check
        m = re.search(r"<script>\n(.*)\n</script>", html, re.S)
        if not m:
            fail("인라인 <script> 블록을 찾지 못함")
        else:
            js = m.group(1)
            node = shutil.which("node") or ("/workspace/.tools/nodejs/nodejs/bin/node" if Path("/workspace/.tools/nodejs/nodejs/bin/node").exists() else None)
            if node:
                with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as tf:
                    tf.write(js)
                    tmp = tf.name
                r = subprocess.run([node, "--check", tmp], capture_output=True, text=True)
                Path(tmp).unlink(missing_ok=True)
                if r.returncode == 0:
                    ok("인라인 JS node --check 문법 통과")
                else:
                    fail("JS 문법 오류: " + r.stderr.strip()[:300])
            else:
                print("  [skip] node 없음 → node --check 생략")
    else:
        fail("www/index.html 없음")

    print("== 5. 아이콘 PNG 해상도 ==")
    for rel, size in [("resources/icon.png", (1024, 1024)), ("resources/icon-foreground.png", (1024, 1024)),
                      ("resources/icon-background.png", (1024, 1024)), ("www/icon-512.png", (512, 512)),
                      ("www/icon-192.png", (192, 192)), ("www/icon-maskable-512.png", (512, 512))]:
        p = ROOT / rel
        if p.exists():
            got = png_size(p)
            if got == size:
                ok(f"{rel} {got[0]}×{got[1]}")
            else:
                fail(f"{rel} 해상도 {got} (기대 {size})")
        else:
            fail(f"{rel} 없음")

    print("== 5-1. 런처 이름 패치 스크립트 ==")
    patch_py = ROOT / "scripts/patch-android-manifest.py"
    if patch_py.exists():
        ptxt = patch_py.read_text(encoding="utf-8")
        if 'LAUNCHER_APP_NAME = "파크스코어"' in ptxt and "def patch_app_name(" in ptxt:
            ok("patch-android-manifest.py: LAUNCHER_APP_NAME = 파크스코어 · patch_app_name()")
        else:
            fail("patch-android-manifest.py 에 런처 이름(파크스코어) 패치가 없습니다")
        if "android:label" in ptxt and "title_activity_main" in ptxt:
            ok("patch-android-manifest.py: android:label · app_name · title_activity_main 치환")
        else:
            fail("patch-android-manifest.py: android:label/title_activity_main 치환 누락")
    else:
        fail("scripts/patch-android-manifest.py 없음")

    print("== 6. 워크플로 필수 단계 ==")
    wf_path = ROOT / ".github/workflows/android-build.yml"
    if wf_path.exists():
        wf = wf_path.read_text(encoding="utf-8")
        for token in ["actions/checkout@v4", "actions/setup-node@v4", "node-version: \"20\"", "java-version: \"17\"",
                      "platforms;android-34", "npm install", "npx cap add android", "patch-android-manifest.py",
                      "npx cap sync android", "./gradlew assembleDebug", "upload-artifact@v4",
                      "parkgolf-simple-score-debug-apk", "capacitor-assets generate --android"]:
            if token in wf:
                ok(f"워크플로: {token}")
            else:
                fail(f"워크플로 누락: {token}")
    else:
        fail("워크플로 파일 없음")

    print("\n=====================================================")
    print(f"VERIFY RESULT: PASS {len(PASSES)} / FAIL {len(ERRORS)}")
    if ERRORS:
        for e in ERRORS:
            print(" - " + e)
    print("=====================================================")
    sys.exit(1 if ERRORS else 0)


if __name__ == "__main__":
    main()
