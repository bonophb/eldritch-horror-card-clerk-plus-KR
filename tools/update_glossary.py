#!/usr/bin/env python3
"""
엘드리치 호러 Card Clerk+ 용어집 반영 스크립트

사용법:
  1. 구글 스프레드시트 [엘드리치 호러 Card Clerk+ 번역 용어집]에서
     '확정 번역(수정란)' 열을 수정합니다.
  2. [파일 -> 다운로드 -> Microsoft Excel (.xlsx)]로 내려받아
     프로젝트의 glossary/ 폴더에 덮어씁니다. (또는 시트별 CSV 파일 5개를 glossary/ 폴더에 넣습니다.)
  3. 프로젝트 루트에서 실행합니다:
       python tools/update_glossary.py
     또는 특정 파일/폴더 경로를 직접 지정합니다:
       python tools/update_glossary.py "경로/용어집.xlsx"

외부 패키지(openpyxl, pandas 등) 없이 Python 3 표준 라이브러리만으로 동작합니다.
"""

from __future__ import annotations

import csv
import datetime
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
GLOSSARY_DIR = ROOT_DIR / "glossary"
OUTPUT_JS = ROOT_DIR / "js" / "i18n_kr.js"
JS_DIR = ROOT_DIR / "js"

CARD_CATEGORY_MAP = {
    "조사자": "investigator",
    "괴물": "monster",
    "유물": "artifact",
    "상태": "condition",
    "주문": "spell",
    "고유 자산": "uniqueAsset",
    "고유자산": "uniqueAsset",
    "일반 자산": "asset",
    "자산": "asset",
    "신화": "mythos",
}

DATA_FILE_CHECKS = [
    ("data_expansion.js", "expansions", None),
    ("data_ancient_one.js", "ancientOnes", None),
    ("data_investigator.js", "cards", "investigator"),
    ("data_monster.js", "cards", "monster"),
    ("data_artifact.js", "cards", "artifact"),
    ("data_condition.js", "cards", "condition"),
    ("data_spell.js", "cards", "spell"),
    ("data_unique_asset.js", "cards", "uniqueAsset"),
    ("data_non_unique_asset.js", "cards", "asset"),
    ("data_mythos.js", "cards", "mythos"),
]


def _col_letters_to_index(col_letters: str) -> int:
    idx = 0
    for ch in col_letters:
        if "A" <= ch <= "Z":
            idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return idx - 1


def read_xlsx_stdlib(xlsx_path: Path) -> dict[str, list[list[str]]]:
    """Read all sheets from an .xlsx file using Python standard library only."""
    ns_main = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    ns_rel = {"r": "http://schemas.openxmlformats.org/package/2006/relationships"}
    rel_attr = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"

    sheets_data: dict[str, list[list[str]]] = {}
    with zipfile.ZipFile(xlsx_path, "r") as zf:
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            sst_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in sst_root.findall("m:si", ns_main):
                parts = [t.text or "" for t in si.findall(".//m:t", ns_main)]
                shared_strings.append("".join(parts))

        rels_root = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
        rid_to_target: dict[str, str] = {}
        for rel in rels_root.findall("r:Relationship", ns_rel):
            rid = rel.attrib.get("Id", "")
            target = rel.attrib.get("Target", "")
            if target.startswith("/"):
                target = target.lstrip("/")
            elif not target.startswith("xl/"):
                target = "xl/" + target
            rid_to_target[rid] = target

        wb_root = ET.fromstring(zf.read("xl/workbook.xml"))
        for sheet in wb_root.findall(".//m:sheets/m:sheet", ns_main):
            name = sheet.attrib.get("name", "")
            rid = sheet.attrib.get(rel_attr, "")
            target = rid_to_target.get(rid)
            if not target or target not in zf.namelist():
                continue

            ws_root = ET.fromstring(zf.read(target))
            rows: list[list[str]] = []
            for row_el in ws_root.findall(".//m:sheetData/m:row", ns_main):
                row_map: dict[int, str] = {}
                max_col = -1
                seq_col = 0
                for c_el in row_el.findall("m:c", ns_main):
                    ref = c_el.attrib.get("r", "")
                    m_col = re.match(r"([A-Z]+)", ref)
                    col_idx = _col_letters_to_index(m_col.group(1)) if m_col else seq_col
                    seq_col = col_idx + 1

                    c_type = c_el.attrib.get("t", "")
                    val = ""
                    if c_type == "s":
                        v_el = c_el.find("m:v", ns_main)
                        if v_el is not None and v_el.text is not None:
                            s_idx = int(v_el.text)
                            val = shared_strings[s_idx] if 0 <= s_idx < len(shared_strings) else ""
                    elif c_type == "inlineStr":
                        parts = [t.text or "" for t in c_el.findall(".//m:t", ns_main)]
                        val = "".join(parts)
                    else:
                        v_el = c_el.find("m:v", ns_main)
                        if v_el is not None and v_el.text is not None:
                            val = v_el.text

                    row_map[col_idx] = val
                    if col_idx > max_col:
                        max_col = col_idx

                if max_col >= 0:
                    row_vals = [row_map.get(i, "") for i in range(max_col + 1)]
                    if any(cell.strip() for cell in row_vals):
                        rows.append(row_vals)
            sheets_data[name] = rows

    return sheets_data


def read_csv_folder(folder: Path) -> dict[str, list[list[str]]]:
    sheets_data: dict[str, list[list[str]]] = {}
    for csv_path in sorted(folder.glob("*.csv")):
        with open(csv_path, "r", encoding="utf-8-sig", newline="") as f:
            rows = [r for r in csv.reader(f) if any(cell.strip() for cell in r)]
        if rows:
            sheets_data[csv_path.stem] = rows
    return sheets_data


def rows_to_dicts(rows: list[list[str]]) -> list[dict[str, str]]:
    if not rows:
        return []
    headers = [h.strip() for h in rows[0]]
    result = []
    for row in rows[1:]:
        d = {}
        for i, h in enumerate(headers):
            if h:
                d[h] = row[i].strip() if i < len(row) else ""
        if any(d.values()):
            result.append(d)
    return result


def pick_translation(row: dict[str, str]) -> tuple[str, bool]:
    fixed = row.get("확정 번역(수정란)", "").strip()
    draft = row.get("한글 번역(초안)", "").strip()
    if fixed:
        return fixed, True
    return draft, False


def build_i18n_dict(sheets_data: dict[str, list[list[str]]], source_label: str) -> dict:
    i18n = {
        "meta": {
            "generatedAt": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source": source_label,
            "totalEntries": 0,
            "confirmedCount": 0,
        },
        "ui": {},
        "decks": {},
        "expansions": {},
        "ancientOnes": {},
        "traits": {},
        "cards": {
            "investigator": {},
            "monster": {},
            "artifact": {},
            "condition": {},
            "spell": {},
            "uniqueAsset": {},
            "asset": {},
            "mythos": {},
        },
    }

    total_entries = 0
    confirmed_count = 0

    for sheet_name, rows in sheets_data.items():
        records = rows_to_dicts(rows)
        if not records:
            continue
        headers = set(records[0].keys())

        if "구분" in headers and "영문 원문" in headers:
            for row in records:
                cat = row.get("구분", "").strip()
                en = row.get("영문 원문", "").strip()
                if not en:
                    continue
                kr, is_confirmed = pick_translation(row)
                if not kr:
                    continue
                total_entries += 1
                if is_confirmed:
                    confirmed_count += 1

                if cat == "UI 텍스트":
                    i18n["ui"][en] = kr
                elif cat == "덱 이름":
                    i18n["decks"][en] = kr
                elif cat == "확장팩":
                    i18n["expansions"][en] = kr
                elif cat == "고대의 존재":
                    i18n["ancientOnes"][en] = kr
                elif cat.startswith("특성"):
                    i18n["traits"][en] = kr
                else:
                    print(f"[경고] 알 수 없는 구분 '{cat}' ({sheet_name}): {en}")

        elif "분류" in headers and "영문 원문" in headers:
            for row in records:
                cat = row.get("분류", "").strip()
                en = row.get("영문 원문", "").strip()
                if not en:
                    continue
                kr, is_confirmed = pick_translation(row)
                if not kr:
                    continue
                card_key = CARD_CATEGORY_MAP.get(cat)
                if not card_key:
                    print(f"[경고] 알 수 없는 분류 '{cat}' ({sheet_name}): {en}")
                    continue
                total_entries += 1
                if is_confirmed:
                    confirmed_count += 1
                i18n["cards"][card_key][en] = kr

    i18n["meta"]["totalEntries"] = total_entries
    i18n["meta"]["confirmedCount"] = confirmed_count
    return i18n


def extract_js_card_names(filepath: Path) -> set[str]:
    txt = filepath.read_text(encoding="utf-8")
    pattern = re.compile(r'\bname\s*:\s*(?:"((?:\\.|[^"\\])*)"|\'((?:\\.|[^\'\\])*)\')')
    matches = []
    for m in pattern.finditer(txt):
        raw = m.group(1) if m.group(1) is not None else m.group(2)
        unescaped = raw.replace("\\'", "'").replace('\\"', '"')
        matches.append(unescaped)
    if "deckData.push" in txt and matches:
        matches = matches[1:]
    return set(matches)


def validate_i18n(i18n: dict) -> bool:
    ok = True
    print("\n=== 용어집 무결성 검증 ===")
    for filename, section, subkey in DATA_FILE_CHECKS:
        js_path = JS_DIR / filename
        if not js_path.exists():
            continue
        js_names = extract_js_card_names(js_path)
        mapping = i18n[section][subkey] if subkey else i18n[section]
        gloss_names = set(mapping.keys())

        missing = sorted(js_names - gloss_names)
        extra = sorted(gloss_names - js_names)

        rev: dict[str, list[str]] = {}
        for en, kr in mapping.items():
            rev.setdefault(kr, []).append(en)
        dups = {kr: ens for kr, ens in rev.items() if len(ens) > 1}

        status = "OK" if not (missing or extra or dups) else "CHECK"
        print(f"  {filename:26s} | 데이터 {len(js_names):3d} / 용어집 {len(gloss_names):3d} | {status}")
        if missing:
            ok = False
            print(f"    - [누락] {missing}")
        if extra:
            print(f"    - [여분] {extra}")
        if dups:
            print(f"    - [한글명 중복 주의] {dups}")
    return ok


def find_source(arg_path: str | None) -> tuple[str, Path]:
    if arg_path:
        p = Path(arg_path).resolve()
        if not p.exists():
            raise FileNotFoundError(f"지정한 경로를 찾을 수 없습니다: {p}")
        if p.is_file() and p.suffix.lower() == ".xlsx":
            return "xlsx", p
        if p.is_dir():
            xlsx_files = sorted(
                [f for f in p.glob("*.xlsx") if not f.name.startswith("~$")],
                key=lambda x: x.stat().st_mtime,
                reverse=True,
            )
            if xlsx_files:
                return "xlsx", xlsx_files[0]
            if list(p.glob("*.csv")):
                return "csv", p
        raise ValueError(f"지원하지 않는 형식입니다(.xlsx 파일 또는 CSV 폴더 필요): {p}")

    if not GLOSSARY_DIR.exists():
        raise FileNotFoundError(f"glossary 폴더가 없습니다: {GLOSSARY_DIR}")

    xlsx_files = sorted(
        [f for f in GLOSSARY_DIR.glob("*.xlsx") if not f.name.startswith("~$")],
        key=lambda x: x.stat().st_mtime,
        reverse=True,
    )
    if xlsx_files:
        return "xlsx", xlsx_files[0]
    if list(GLOSSARY_DIR.glob("*.csv")):
        return "csv", GLOSSARY_DIR

    raise FileNotFoundError(
        f"{GLOSSARY_DIR} 안에 .xlsx 또는 .csv 용어집 파일이 없습니다.\n"
        "구글 스프레드시트에서 [파일 -> 다운로드 -> Microsoft Excel (.xlsx)]로 내려받아 glossary/ 폴더에 넣어주세요."
    )


def write_i18n_js(i18n: dict, out_path: Path) -> None:
    payload = json.dumps(i18n, ensure_ascii=False, indent=2)
    header = (
        "// 자동 생성 파일 - 직접 수정하거나 tools/update_glossary.py로 용어집에서 다시 생성하세요.\n"
        f"// 생성 시각: {i18n['meta']['generatedAt']}\n"
        f"// 원본: {i18n['meta']['source']}\n"
        f"// 총 항목: {i18n['meta']['totalEntries']}개 (확정 번역 적용: {i18n['meta']['confirmedCount']}개)\n\n"
    )
    out_path.write_text(header + f"const I18N_KR = {payload};\n", encoding="utf-8")


def main() -> int:
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    try:
        mode, src_path = find_source(arg)
    except Exception as exc:
        print(f"[오류] {exc}")
        return 1

    print(f"용어집 읽는 중 ({mode.upper()}): {src_path}")
    sheets_data = read_xlsx_stdlib(src_path) if mode == "xlsx" else read_csv_folder(src_path)
    print(f"불러온 시트 ({len(sheets_data)}개): {', '.join(sheets_data.keys())}")

    i18n = build_i18n_dict(sheets_data, src_path.name)
    validate_i18n(i18n)
    write_i18n_js(i18n, OUTPUT_JS)

    print(
        f"\n[완료] {OUTPUT_JS.relative_to(ROOT_DIR)} 갱신 완료! "
        f"(총 {i18n['meta']['totalEntries']}개 항목 / 확정 번역 {i18n['meta']['confirmedCount']}개 반영)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
