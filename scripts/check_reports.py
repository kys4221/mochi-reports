"""
Mochi Briefing (`@mochi_briefing`) latest_reports.json & 리포트 HTML 무결성 검증 스크립트.
- 사용법: python scripts/check_reports.py [--json latest_reports.json]
- 종료 코드: ERROR 0건이면 0, 1건 이상이면 1
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import List, Tuple

BASE_URL = "https://kys4221.github.io/mochi-reports/"
REPORTS_URL_PREFIX = f"{BASE_URL}reports/"
ARCHIVE_TITLE_EXPECTED = "📂 지난 브리핑 모아보기"
ARCHIVE_URL_EXPECTED = BASE_URL

SLOT_KEY_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-(am|pm)$")
ISO_KST_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+09:00$")
GENERIC_KEYWORDS = {"오늘", "경제", "환율", "뉴스", "브리핑", "주식", "증시"}
BAD_URL_CHARS = ("[", "]", "(", ")", "\n", "\r", "\t")


def utf16_len(s: str) -> int:
    """JavaScript String.prototype.length (UTF-16 코드 유닛 길이)."""
    return len(s.encode("utf-16-le")) // 2


def codepoint_len(s: str) -> int:
    """JavaScript Array.from(s).length (유니코드 코드 포인트 길이)."""
    return len(s)


def validate_url(url: str, ctx: str, repo_root: Path, errors: List[str], warnings: List[str]) -> None:
    if not isinstance(url, str) or not url:
        errors.append(f"[{ctx}] url이 비어 있거나 문자열이 아닙니다.")
        return
    if url != url.strip():
        errors.append(f"[{ctx}] url 앞뒤에 공백이 포함되어 있습니다: {url!r}")
    for ch in BAD_URL_CHARS:
        if ch in url:
            errors.append(f"[{ctx}] url에 금지 문자({ch!r})가 포함되어 있습니다: {url!r}")
    if not url.startswith("https://"):
        errors.append(f"[{ctx}] url은 'https://'로 시작해야 합니다: {url!r}")
        return
    if url.startswith(REPORTS_URL_PREFIX):
        rel = url[len(BASE_URL):]
        local_file = repo_root / rel
        if not local_file.is_file():
            errors.append(f"[{ctx}] 연결된 로컬 HTML 파일이 존재하지 않습니다: {rel}")


def validate_title(title: str, ctx: str, errors: List[str]) -> None:
    if not isinstance(title, str) or not title.strip():
        errors.append(f"[{ctx}] title이 비어 있습니다.")
        return
    cp = codepoint_len(title)
    u16 = utf16_len(title)
    if cp > 19 or u16 > 20:
        errors.append(
            f"[{ctx}] 버튼 title 길이 초과 (Array.from={cp}/19, UTF-16={u16}/20): {title!r}"
        )


def validate_latest_reports(json_path: Path, repo_root: Path) -> Tuple[List[str], List[str]]:
    errors: List[str] = []
    warnings: List[str] = []

    if not json_path.is_file():
        return [f"파일을 찾을 수 없습니다: {json_path}"], warnings

    try:
        data = json.loads(json_path.read_text(encoding="utf-8"))
    except Exception as e:  # noqa: BLE001
        return [f"JSON 파싱 실패: {e}"], warnings

    if not isinstance(data, dict):
        return ["최상위 JSON은 객체(dict)여야 합니다."], warnings

    # 1. updated_at
    updated_at = data.get("updated_at")
    if not isinstance(updated_at, str) or not ISO_KST_RE.match(updated_at):
        warnings.append(f"[updated_at] KST ISO-8601 형식(YYYY-MM-DDTHH:MM:SS+09:00) 권장: {updated_at!r}")

    # 2. archive
    archive = data.get("archive")
    if not isinstance(archive, dict):
        errors.append("[archive] 객체가 누락되었습니다.")
    else:
        a_title = archive.get("title", "")
        a_url = archive.get("url", "")
        validate_title(a_title, "archive.title", errors)
        validate_url(a_url, "archive.url", repo_root, errors, warnings)
        if a_title != ARCHIVE_TITLE_EXPECTED:
            warnings.append(f"[archive.title] 고정 값({ARCHIVE_TITLE_EXPECTED!r})과 다릅니다: {a_title!r}")
        if a_url != ARCHIVE_URL_EXPECTED:
            errors.append(f"[archive.url] 고정 값({ARCHIVE_URL_EXPECTED!r})과 다릅니다: {a_url!r}")

    # 3. 최상위 reports (3개: 최신 2개 + archive 1개)
    top_reports = data.get("reports")
    if not isinstance(top_reports, list) or len(top_reports) != 3:
        errors.append(f"[reports] 최상위 reports는 3개(리포트 2 + 아카이브 1)여야 합니다. 현재: {type(top_reports).__name__}({len(top_reports) if isinstance(top_reports, list) else 'N/A'})")
    else:
        for i, item in enumerate(top_reports):
            if not isinstance(item, dict):
                errors.append(f"[reports[{i}]] 항목이 객체가 아닙니다.")
                continue
            validate_title(item.get("title", ""), f"reports[{i}].title", errors)
            validate_url(item.get("url", ""), f"reports[{i}].url", repo_root, errors, warnings)
        if isinstance(top_reports[-1], dict) and top_reports[-1].get("url") != ARCHIVE_URL_EXPECTED:
            warnings.append("[reports[2]] 마지막 버튼이 아카이브 URL이 아닙니다.")

    # 4. by_slot
    by_slot = data.get("by_slot")
    if not isinstance(by_slot, dict) or not by_slot:
        errors.append("[by_slot] 비어 있거나 객체가 아닙니다.")
    else:
        seen_keywords: dict[str, List[str]] = {}
        for slot_key, slot_val in by_slot.items():
            if not SLOT_KEY_RE.match(slot_key):
                errors.append(f"[by_slot.{slot_key}] 키 형식이 YYYY-MM-DD-(am|pm)이 아닙니다.")
            if not isinstance(slot_val, dict):
                errors.append(f"[by_slot.{slot_key}] 값이 객체가 아닙니다.")
                continue

            if not isinstance(slot_val.get("label"), str) or not slot_val["label"].strip():
                errors.append(f"[by_slot.{slot_key}.label] 비어 있습니다.")
            if not isinstance(slot_val.get("public_reply"), str) or not slot_val["public_reply"].strip():
                errors.append(f"[by_slot.{slot_key}.public_reply] 비어 있습니다.")

            kws = slot_val.get("keywords")
            if not isinstance(kws, list) or len(kws) < 2:
                errors.append(f"[by_slot.{slot_key}.keywords] 최소 2개 이상의 키워드 리스트여야 합니다.")
            else:
                for kw in kws:
                    if not isinstance(kw, str) or not kw.strip():
                        errors.append(f"[by_slot.{slot_key}.keywords] 빈 키워드가 포함되어 있습니다.")
                        continue
                    norm = kw.strip().lower()
                    if norm in GENERIC_KEYWORDS:
                        warnings.append(f"[by_slot.{slot_key}.keywords] 범용 키워드 단독 사용 주의: {kw!r}")
                    seen_keywords.setdefault(norm, []).append(slot_key)

            s_reports = slot_val.get("reports")
            if not isinstance(s_reports, list) or len(s_reports) != 2:
                errors.append(f"[by_slot.{slot_key}.reports] 리포트는 정확히 2개여야 합니다 (archive는 worker.js가 자동 부착).")
            else:
                for idx_r, rep in enumerate(s_reports):
                    if not isinstance(rep, dict):
                        errors.append(f"[by_slot.{slot_key}.reports[{idx_r}]] 객체가 아닙니다.")
                        continue
                    validate_title(rep.get("title", ""), f"by_slot.{slot_key}.reports[{idx_r}].title", errors)
                    validate_url(rep.get("url", ""), f"by_slot.{slot_key}.reports[{idx_r}].url", repo_root, errors, warnings)

        # 회차 간 중복 키워드 검사
        for kw, slots in seen_keywords.items():
            if len(set(slots)) > 1:
                warnings.append(f"[keywords 중복] {kw!r} 키워드가 여러 회차에 중복 등록됨: {', '.join(slots)}")

    # 5. by_media
    by_media = data.get("by_media")
    if by_media is not None and not isinstance(by_media, dict):
        errors.append("[by_media] 객체(dict)여야 합니다.")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="mochi-reports latest_reports.json 무결성 검증기")
    parser.add_argument(
        "--root",
        type=str,
        default=None,
        help="검사할 저장소 루트 디렉터리 (미지정 시 스크립트 기준 상위 폴더 parent.parent)",
    )
    parser.add_argument("--json", type=str, default="latest_reports.json", help="검증할 JSON 파일 경로")
    args = parser.parse_args()

    script_dir = Path(__file__).resolve().parent
    repo_root = Path(args.root).resolve() if args.root else script_dir.parent
    json_path = Path(args.json)
    if not json_path.is_absolute():
        json_path = repo_root / json_path

    errors, warnings = validate_latest_reports(json_path, repo_root)

    print(f"=== Mochi Reports 검증 결과 ({repo_root.name}/{json_path.name}) ===")
    if warnings:
        print(f"⚠️ WARNING ({len(warnings)}건):")
        for w in warnings:
            print(f"   - {w}")
    else:
        print("✅ WARNING: 0건")

    if errors:
        print(f"❌ ERROR ({len(errors)}건):")
        for e in errors:
            print(f"   - {e}")
        return 1

    print("✅ ERROR: 0건 — 배포 가능 상태입니다.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
