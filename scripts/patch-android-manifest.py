#!/usr/bin/env python3
"""npx cap add android 가 만든 Android 프로젝트를 보정한다 (GitHub Actions 8단계에서 실행).

1) AndroidManifest.xml —
   인터넷(INTERNET) 권한을 중복 없이 추가한다.
   · 이 앱은 위치(GPS)·연락처 등 다른 권한을 쓰지 않는다. (오프라인 스코어 + 선택적 Supabase 전광판 연동만)
   · 파일 내보내기는 Capacitor Filesystem(CACHE) + Share 를 쓰므로 저장소 권한도 필요 없다.
2) 런처 이름 —
   AndroidManifest.xml 의 android:label 과 res/values/strings.xml 의 app_name · title_activity_main 을
   "파크스코어" (5자)로 맞춘다.
   홈 화면 아이콘 밑 이름이 잘리지 않고 정확히 5자로 나오게 한다.
   (앱 내부 헤더 · document.title · 스토어 공식 이름은 「파크스코어 · 파크골프 초간단 스코어」 그대로)

   사용법:  python3 scripts/patch-android-manifest.py [AndroidManifest.xml 경로]
   기본 경로: android/app/src/main/AndroidManifest.xml
"""
import re
import sys
from pathlib import Path

PERMISSIONS = [
    "android.permission.INTERNET",
]

DEFAULT_PATH = "android/app/src/main/AndroidManifest.xml"
LAUNCHER_APP_NAME = "파크스코어"  # 폰 홈 화면 아이콘 밑 이름 (v3.1 · 5자)


def insert_before_application(text: str, block: str) -> str:
    m = re.search(r"^[ \t]*<application\b", text, re.M)
    if not m:
        raise SystemExit("AndroidManifest.xml 에 <application> 태그가 없습니다.")
    return text[: m.start()] + block + text[m.start():]


def patch(manifest_path: Path) -> bool:
    text = manifest_path.read_text(encoding="utf-8")
    added = []
    missing = [p for p in PERMISSIONS if f'android:name="{p}"' not in text]
    if missing:
        block = "".join(f'    <uses-permission android:name="{p}" />\n' for p in missing) + "\n"
        text = insert_before_application(text, block)
        added.extend(missing)
    if added:
        manifest_path.write_text(text, encoding="utf-8")
        print("[patch] 추가됨: " + ", ".join(added))
    else:
        print("[patch] 이미 인터넷 권한 선언이 있습니다. 변경 없음.")
    return bool(added)


def _replace_string_value(xml: str, name: str, value: str) -> str:
    """strings.xml 의 <string name="...">값</string> 을 value 로 치환(없으면 추가)."""
    pat = rf'(<string\s+name="{name}"[^>]*>)[^<]*(</string>)'
    new_xml, n = re.subn(pat, lambda m: m.group(1) + value + m.group(2), xml)
    if n > 0:
        return new_xml
    if "</resources>" not in xml:
        raise SystemExit("strings.xml 에 </resources> 가 없습니다.")
    return xml.replace("</resources>", f'    <string name="{name}">{value}</string>\n</resources>')


def patch_app_name(manifest_path: Path, app_name: str = LAUNCHER_APP_NAME) -> None:
    """런처 이름(AndroidManifest android:label · strings.xml app_name·title_activity_main)을 '파크스코어'로 고정한다.

    스토어 공식 이름·앱 내부 헤더는 「파크스코어 · 파크골프 초간단 스코어」이지만,
    갤럭시 런처에서 '...' 없이 한 줄로 보이도록 런처 label 만 5자로 줄인다.
    """
    text = manifest_path.read_text(encoding="utf-8")

    def _label_sub(m):
        return m.group(1) + f'android:label="{app_name}"'

    new_text, n = re.subn(r'(<application\b[^>]*?\s)android:label="[^"]*"', _label_sub, text)
    if n == 0:
        new_text, n = re.subn(r'<application\b', f'<application android:label="{app_name}"', text, count=1)
    if n == 0:
        raise SystemExit("AndroidManifest.xml 에 <application> 태그가 없습니다.")
    if new_text != text:
        manifest_path.write_text(new_text, encoding="utf-8")
    print(f"[patch] 런처 이름 android:label = {app_name} ({n}곳)")

    strings_path = manifest_path.resolve().parent / "res" / "values" / "strings.xml"
    if not strings_path.is_file():
        raise SystemExit(f"[app_name] strings.xml 을 찾을 수 없습니다: {strings_path}")
    sx = strings_path.read_text(encoding="utf-8")
    sx = _replace_string_value(sx, "app_name", app_name)
    sx = _replace_string_value(sx, "title_activity_main", app_name)
    strings_path.write_text(sx, encoding="utf-8")

    chk_strings = strings_path.read_text(encoding="utf-8")
    got = {}
    for key in ("app_name", "title_activity_main"):
        m = re.search(rf'<string\s+name="{key}"[^>]*>(.*?)</string>', chk_strings, re.S)
        got[key] = (m.group(1).strip() if m else "")
    if got["app_name"] != app_name or got["title_activity_main"] != app_name:
        raise SystemExit(f"[app_name] 치환 실패: {got} != {app_name!r}")
    print(f"[patch] strings.xml app_name · title_activity_main = {app_name}")

    chk = manifest_path.read_text(encoding="utf-8")
    if f'android:label="{app_name}"' not in chk:
        raise SystemExit("런처 이름(android:label) 적용을 확인하지 못했습니다.")


def main() -> None:
    path = Path(sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH)
    if not path.exists():
        raise SystemExit(f"파일을 찾을 수 없습니다: {path} (먼저 npx cap add android 를 실행하세요)")
    patch(path)

    text = path.read_text(encoding="utf-8")
    for token in PERMISSIONS:
        count = text.count(f'android:name="{token}"')
        print(f"[check] {token}: {count}회")
        if count != 1:
            raise SystemExit(f"권한 선언이 정확히 1회가 아닙니다: {token} ({count}회)")

    patch_app_name(path)


if __name__ == "__main__":
    main()
