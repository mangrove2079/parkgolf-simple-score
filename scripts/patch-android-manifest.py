#!/usr/bin/env python3
"""npx cap add android 가 만든 AndroidManifest.xml 에 인터넷(INTERNET) 권한을 중복 없이 추가한다.
   · 이 앱은 위치(GPS)·연락처 등 다른 권한을 쓰지 않는다. (오프라인 스코어 + 선택적 Supabase 전광판 연동만)
   · 파일 내보내기는 Capacitor Filesystem(CACHE) + Share 를 쓰므로 저장소 권한도 필요 없다.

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


if __name__ == "__main__":
    main()
