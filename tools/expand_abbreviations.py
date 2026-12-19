#!/usr/bin/env python3
"""Chèn tên tiếng Anh sau mỗi từ viết tắt ở lần dùng đầu tiên trong từng cheatsheet,
và sinh bảng tra `cheatsheets/thuat-ngu-viet-tat.md` theo lĩnh vực.

Dạng chèn: "ABC (Full English Name)". Dữ liệu ở `tools/glossary_data.py`.
Không đụng vào code, công thức, liên kết, tiêu đề, mục Nguồn. Chạy lại được nhiều lần (không chèn trùng).

    python tools/expand_abbreviations.py            # chèn và sinh bảng tra
    python tools/expand_abbreviations.py --check    # chỉ báo cáo, không ghi
"""
from __future__ import annotations

import glob
import io
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glossary_data import DOMAINS, E  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SHEETS = ROOT / "cheatsheets"
GLOSSARY = SHEETS / "thuat-ngu-viet-tat.md"
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


def blank(text: str, pattern: str, flags=0) -> str:
    return re.sub(pattern, lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=flags)


_ENG = sorted({e[1] for e in E}, key=len, reverse=True)
EXPANSION = re.compile(r"\((?:" + "|".join(re.escape(x) for x in _ENG) + r")[^()]*\)")


def mask(text: str, headings: bool) -> str:
    """Thay mọi phần không phải văn xuôi bằng khoảng trắng (giữ nguyên độ dài và vị trí)."""
    t = text
    cut = t.find("\n## Nguồn")
    if cut >= 0:
        t = t[:cut] + re.sub(r"[^\n]", " ", t[cut:])
    t = blank(t, EXPANSION.pattern)          # phần đã chèn ở lần chạy trước
    t = blank(t, r"```.*?```", re.S)
    t = blank(t, r"\$\$.*?\$\$", re.S)
    t = blank(t, r"\$[^$\n]+\$")
    t = blank(t, r"`[^`\n]*`")
    t = blank(t, r"!?\[[^\]\n]*\]\([^)\n]*\)")
    t = blank(t, r"<[^>\n]+>")
    t = blank(t, r"^> \*\*(?:Dùng nhiều ở|Đọc trước):.*$", re.M)   # dòng liệt kê giáo trình và liên kết
    if headings:
        t = blank(t, r"^#{1,6} .*$", re.M)
    return t


def sheet_no(path: str) -> int:
    return int(Path(path).name[:2])


def key_regex(key: str) -> re.Pattern:
    tail = "" if key.endswith(")") else r"(?!\()"      # "AR(1)", "SE(3)": không cắt giữa biểu thức
    return re.compile(r"(?<![A-Za-z0-9_\-])" + re.escape(key) + r"(?![A-Za-z0-9_\-])" + tail)


ENGLISH_PAREN = re.compile(r"(?:\*\*|\*|_)?\s?\([A-Za-z][A-Za-z0-9\-–'’/+²³.:]{2,}(?: [A-Za-z0-9\-–'’/+²³.:,]{1,})+\)")

STD_PAREN = re.compile(r"(\s?)\((?:ISO|RFC|IEEE|SAE|IEC|EN|ITU-T|CiA|AN|NXP)\b")


def find_matches(masked: str, entries):
    """Trả về [(start, end, entry)] đã loại các khớp nằm trong khớp của khóa dài hơn."""
    allm = []
    for ent in entries:
        for m in key_regex(ent[0]).finditer(masked):
            allm.append((m.start(), m.end(), ent))
    allm.sort(key=lambda x: (-(x[1] - x[0]), x[0]))
    taken, keep = [], []
    for s, e, ent in allm:
        if any(s < te and ts < e for ts, te in taken):
            continue
        taken.append((s, e))
        keep.append((s, e, ent))
    return sorted(keep)


def process(path: Path, apply: bool, report):
    text = open(path, encoding="utf-8", newline="").read()
    crlf = "\r\n" in text
    text = text.replace("\r\n", "\n")
    n = sheet_no(str(path))
    entries = [e for e in E if "sheets" not in e[4] or n in e[4]["sheets"]]
    body = mask(text, headings=True)
    full = mask(text, headings=False)
    matches = find_matches(body, entries)
    seen = defaultdict(list)
    for s, e, ent in matches:
        seen[ent[4].get("family", ent[0])].append((s, e, ent))
    inserts, satisfied, replaced = [], [], []
    for fam, occ in seen.items():
        occ.sort()
        s, e, ent = occ[0]                     # chỉ xét lần xuất hiện sớm nhất trong văn xuôi
        if not ent[4].get("insert", True):
            continue
        e2 = e
        while text[e2:e2 + 1] in ("*", "_") and e2 < len(text):
            e2 += 1
        if re.match(r"\s?\(" + re.escape(ent[1]), text[e2:e2 + 200]):
            satisfied.append(fam)              # đã chèn ở lần chạy trước
            continue
        std = STD_PAREN.match(text[e:e + 40])
        if std:                                # "ABC (ISO 1234)" -> "ABC (Full Name, ISO 1234)"
            at = e + len(std.group(1)) + 1
            inserts.append((at, at, f"{ent[1]}, ", ent[0]))
            continue
        if ENGLISH_PAREN.match(text[e:e + 90]):
            satisfied.append(fam)
            continue
        wrapped = text[s - 1:s] == "(" and text[e:e + 1] == ")"
        if wrapped:
            before = re.sub(r"[\s\-–]+", "", text[max(0, s - 90):s - 1].lower())
            if re.sub(r"[\s\-–]+", "", ent[1].lower().split(" (")[0]) in before:
                satisfied.append(fam)          # "Full Name (ABC)": đã có tên đầy đủ ngay trước
                continue
            # "Tên tiếng Việt (ABC)" -> "Tên tiếng Việt ABC (Full Name)"
            inserts.append((s - 1, e + 1, f"{ent[0]} ({ent[1]})", ent[0]))
            replaced.append(fam)
            continue
        pos = e
        while text[pos:pos + 1] in "*_" and pos < len(text):
            pos += 1
        inserts.append((pos, pos, f" ({ent[1]})", ent[0]))
    inserts.sort(reverse=True)
    out = text
    for lo, hi, add, _ in inserts:
        out = out[:lo] + add + out[hi:]
    if apply and out != text:
        open(path, "w", encoding="utf-8", newline="").write(out.replace("\n", "\r\n") if crlf else out)
    report.append((n, len(inserts), sorted(satisfied), len(replaced)))
    present = {}
    for s, e, ent in find_matches(full, entries):
        present.setdefault((ent[0], tuple(sorted(ent[4].get("sheets", [])))), set()).add(n)
    return present


def sheet_titles():
    t = {}
    for f in sorted(glob.glob(str(SHEETS / "[0-9][0-9]-*.md"))):
        first = Path(f).read_text(encoding="utf-8").split("\n", 1)[0].lstrip("# ").strip()
        t[sheet_no(f)] = (Path(f).name, re.sub(r"^\d+\.\s*", "", first))
    return t


def build_glossary(used, titles):
    L = ["# Thuật ngữ viết tắt trong các cheatsheet", "",
         "Tra nhanh các từ viết tắt dùng trong [19 cheatsheet](README.md), nhóm theo lĩnh vực. Cột cuối cho biết cheatsheet nào có dùng. "
         "Trong từng cheatsheet, mỗi từ viết tắt được viết đầy đủ một lần ở lần dùng đầu tiên theo dạng *ABC (Full English Name)*.", "",
         "Một số từ viết tắt có nhiều nghĩa tùy lĩnh vực (ví dụ MAC, ID, DC): các nghĩa nằm ở các hàng riêng và cột cheatsheet cho biết nghĩa nào đang dùng. "
         "Tên riêng của sản phẩm hoặc thư viện (STM32, FreeRTOS, PyTorch, ...) không phải viết tắt nên không có trong bảng.", "",
         "Bảng này và phần chèn tên đầy đủ được sinh từ `tools/glossary_data.py` bằng `tools/expand_abbreviations.py`; "
         "thêm cheatsheet hoặc từ viết tắt mới thì sửa tệp dữ liệu rồi chạy lại.", "", "## Lĩnh vực", ""]
    rows = defaultdict(list)
    for term, eng, vi, dom, opt in E:
        key = (term, tuple(sorted(opt.get("sheets", []))))
        if key in used:
            rows[dom].append((term, eng, vi, sorted(used[key])))
    for i, d in enumerate(DOMAINS, 1):
        if rows[d]:
            L.append(f"{i}. [{d}](#{i}-" + re.sub(r"[^\w\s-]", "", d.lower()).strip().replace(" ", "-").replace(",", "") + f") ({len(rows[d])})")
    L.append("")
    az = []
    for i, d in enumerate(DOMAINS, 1):
        if not rows[d]:
            continue
        L += [f"## {i}. {d}", "", "| Viết tắt | Tên tiếng Anh | Nghĩa | Cheatsheet |", "|---|---|---|---|"]
        for term, eng, vi, ns in sorted(rows[d], key=lambda r: r[0].lower()):
            links = ", ".join(f"[{n:02d}]({titles[n][0]})" for n in ns)
            L.append(f"| **{term}** | {eng} | {vi} | {links} |")
            az.append((term, i))
        L.append("")
    L += ["## Tra theo bảng chữ cái", "",
          "Mỗi mục ghi số lĩnh vực ở trên.", ""]
    letters = defaultdict(list)
    for term, i in sorted(set(az), key=lambda r: (r[0].lower(), r[1])):
        letters[term[0].upper() if term[0].isalpha() else "#"].append(f"{term} ({i})")
    for k in sorted(letters):
        L.append(f"**{k}:** " + " · ".join(letters[k]) + "  ")
    L += ["", "## Cheatsheet", ""]
    for n, (f, t) in sorted(titles.items()):
        L.append(f"- [{n:02d}]({f}): {t}")
    L.append("")
    return "\n".join(L)


def main():
    apply = "--check" not in sys.argv
    report, used = [], {}
    for f in sorted(glob.glob(str(SHEETS / "[0-9][0-9]-*.md"))):
        for k, v in process(Path(f), apply, report).items():
            used.setdefault(k, set()).update(v)
    titles = sheet_titles()
    for n, c, sat, rep in report:
        print(f"{n:02d}: chèn {c:3d} (trong đó {rep} chỗ đổi từ '(ABC)'); đã có sẵn: {', '.join(sat) if sat else '-'}")
    unused = [e[0] for e in E if (e[0], tuple(sorted(e[4].get("sheets", [])))) not in used]
    print("Không xuất hiện trong cheatsheet nào:", ", ".join(unused) or "-")
    if apply:
        open(GLOSSARY, "w", encoding="utf-8", newline="\n").write(build_glossary(used, titles))
        print("Đã ghi", GLOSSARY)


if __name__ == "__main__":
    main()
