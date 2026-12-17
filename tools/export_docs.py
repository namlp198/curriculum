"""Xuất lessons, labs của các giáo trình và cheatsheets của repo này sang HTML và PDF.

Cách dùng (chạy từ thư mục gốc của repo mục lục):
    python tools/export_docs.py                 # cả 5 giáo trình và cheatsheets
    python tools/export_docs.py slam            # repo có tên chứa "slam"
    python tools/export_docs.py cheatsheets     # chỉ cheatsheets/ của repo này
    python tools/export_docs.py --no-pdf        # chỉ HTML

Đầu ra: <module>/export/{lessons,labs}/*.{html,pdf} và cheatsheets/export/*.{html,pdf}
"""

from __future__ import annotations

import argparse
import base64
import html
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath
from urllib.parse import quote, unquote

from latex2mathml.converter import convert as latex_to_mathml
from markdown_it import MarkdownIt
from mdit_py_plugins.dollarmath import dollarmath_plugin
from mdit_py_plugins.tasklists import tasklists_plugin
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name
from pygments.util import ClassNotFound

ROOT = Path(__file__).resolve().parent.parent
MERMAID_JS = ROOT / ".venv" / "mermaid" / "node_modules" / "mermaid" / "dist" / "mermaid.min.js"
CHEATSHEETS = "cheatsheets"
MARKER = '<meta name="generator" content="curriculum-export">'

CSS = """
body { font: 16px/1.6 "Segoe UI", system-ui, sans-serif; color: #1f2328; background: #fff;
       max-width: 900px; margin: 0 auto; padding: 24px; overflow-wrap: break-word; }
h1, h2, h3, h4 { line-height: 1.3; break-after: avoid; }
h1, h2 { border-bottom: 1px solid #d1d9e0; padding-bottom: .3em; }
a { color: #0969da; }
code { font-family: Consolas, "Cascadia Mono", monospace; font-size: .9em; background: #f0f1f3;
       border-radius: 4px; padding: .1em .3em; }
pre { background: #f6f8fa; border-radius: 6px; padding: 12px; overflow-x: auto; }
pre code { background: none; padding: 0; }
table { border-collapse: collapse; width: 100%; margin: 1em 0; }
th, td { border: 1px solid #d1d9e0; padding: 6px 10px; text-align: left; vertical-align: top; }
th { background: #f6f8fa; }
tr { break-inside: avoid; }
blockquote { margin: 1em 0; padding: 0 1em; color: #59636e; border-left: 4px solid #d1d9e0; }
img, svg { max-width: 100%; }
ul.contains-task-list { list-style: none; padding-left: 1em; }
@media print {
  body { font-size: 10.5pt; max-width: none; padding: 0; }
  pre { white-space: pre-wrap; }
  table { font-size: 9.5pt; }
}
""" + HtmlFormatter(style="default").get_style_defs("pre")

# Cheatsheet: hình căn giữa, bản in chữ nhỏ và khít hơn.
CHEATSHEET_CSS = """
img { display: block; margin: .6em auto; }
td math, th math { font-size: 1.02em; }
math[display="block"] { margin: .7em 0; }
@media print {
  body { font-size: 9.5pt; line-height: 1.42; }
  h1 { font-size: 18pt; margin: 0 0 .4em; }
  h2 { font-size: 13pt; margin: 1em 0 .4em; }
  table { font-size: 9pt; margin: .6em 0; }
  th, td { padding: 3px 7px; }
  p, ul, ol { margin: .45em 0; }
  img { max-height: 68mm; break-inside: avoid; }
}
"""


def render_code(code: str, lang: str, _attrs: str) -> str:
    if lang == "mermaid":
        return f'<pre class="mermaid">{html.escape(code)}</pre>'
    try:
        lexer = get_lexer_by_name(lang)
    except ClassNotFound:
        return f"<pre><code>{html.escape(code)}</code></pre>"
    return f"<pre><code>{highlight(code, lexer, HtmlFormatter(nowrap=True))}</code></pre>"


# Tên hàm cần khoảng cách hai bên; latex2mathml xuất chúng như biến thường.
FUNCTION_NAMES = ("sin|cos|tan|arcsin|arccos|arctan|ln|log|exp|Exp|Log|atan2|diag|tr|rank|softmax|clamp|round|"
                  "Var|Cov|argmin|argmax")


def render_math(content: str, options: dict) -> str:
    mathml = latex_to_mathml(content, display="block" if options["display_mode"] else "inline")
    # Dấu | và ‖ mặc định co giãn theo từng phía nên hai bên lệch cỡ nhau.
    mathml = re.sub(r"<mo[^>]*>(&#x02016;|&#x0007C;)</mo>",
                    r'<mo stretchy="false" lspace="0.05em" rspace="0.05em">\1</mo>', mathml)
    # Dấu phẩy thập phân viết {,}: gộp thành một số để không bị chèn khoảng trắng.
    mathml = re.sub(r"<mn>(\d+)</mn><mrow><mo>&#x0002C;</mo></mrow><mn>(\d+)</mn>", r"<mn>\1,\2</mn>", mathml)
    # Dấu trừ một ngôi (sau dấu =, ngoặc mở, dấu phẩy hoặc ở đầu) không có khoảng cách.
    mathml = re.sub(r"((?:&#x0003D;|&#x00028;|&#x0002C;|\[)</mo>|<math[^>]*><mrow>)<mo>&#x02212;</mo>",
                    r'\1<mo form="prefix" lspace="0" rspace="0">&#x02212;</mo>', mathml)
    return re.sub(rf"<m([io])[^>]*>({FUNCTION_NAMES})</m\1>",
                  r'<mo form="prefix" stretchy="false" lspace="0.17em" rspace="0.12em">\2</mo>', mathml)


def make_parser() -> MarkdownIt:
    # html=False: thẻ HTML thô trong Markdown được hiển thị như chữ, không được thực thi.
    md = MarkdownIt("commonmark", {"html": False, "highlight": render_code})
    md.enable(["table", "strikethrough"])
    md.use(tasklists_plugin)
    md.use(dollarmath_plugin, allow_space=False, allow_digits=False, renderer=render_math)
    return md


def git_markdown(repo: Path) -> list[PurePosixPath]:
    out = subprocess.run(
        ["git", "-C", str(repo), "ls-files", "-z", "*.md"],
        capture_output=True, check=True,
    ).stdout.decode("utf-8")
    return [PurePosixPath(p) for p in out.split("\0") if p and "export" not in PurePosixPath(p).parts]


def plan(repo: Path) -> dict[PurePosixPath, PurePosixPath]:
    """Trả về {tệp nguồn: đường dẫn đầu ra không có phần mở rộng}, tính từ gốc repo."""
    if repo == ROOT:
        # Đọc thẳng từ đĩa để xuất được cả cheatsheet chưa commit.
        return {PurePosixPath(CHEATSHEETS, p.name): PurePosixPath(CHEATSHEETS, "export", p.stem)
                for p in (ROOT / CHEATSHEETS).glob("*.md")}
    result = {}
    embedded = repo.name.startswith("embedded-")
    for src in git_markdown(repo):
        parts = src.parts
        if embedded and parts[0] == "labs":
            # labs/module-XX/... -> labs/module-XX/export/...
            depth = 2 if len(parts) > 2 else 1
            out = PurePosixPath(*parts[:depth], "export", *parts[depth:])
        elif embedded and len(parts) == 2 and re.match(r"0[1-8]-", parts[0]):
            # Module lý thuyết là một tệp .md nằm trong thư mục phần.
            out = PurePosixPath(parts[0], "export", parts[1])
        elif not embedded and len(parts) > 2 and parts[1] in ("lessons", "labs"):
            out = PurePosixPath(parts[0], "export", *parts[1:])
        else:
            continue
        result[src] = out.with_suffix("")
    return result


def rewrite_links(tokens, repo: Path, src: PurePosixPath, out: PurePosixPath,
                  mapping: dict, for_pdf: bool) -> None:
    for token in tokens:
        if token.children:
            rewrite_links(token.children, repo, src, out, mapping, for_pdf)
        attr = {"link_open": "href", "image": "src"}.get(token.type)
        if attr is None:
            continue
        href = token.attrGet(attr) or ""
        if re.match(r"^([a-z][a-z0-9+.-]*:|#|//)", href, re.I):
            continue
        if for_pdf and attr == "href":
            # Liên kết tương đối trong PDF sẽ thành đường dẫn file:// của máy xuất: bỏ đi.
            token.attrs.pop("href", None)
            continue
        path, _, fragment = href.partition("#")
        target = PurePosixPath(os.path.normpath((src.parent / unquote(path)).as_posix()).replace("\\", "/"))
        if attr == "src" and repo == ROOT and target.suffix == ".svg":
            # Nhúng hình để tệp HTML dùng độc lập được.
            data = base64.b64encode((repo / target).read_bytes()).decode("ascii")
            token.attrSet(attr, f"data:image/svg+xml;base64,{data}")
            continue
        if target in mapping:
            dest = mapping[target].as_posix() + ".html"
        else:
            dest = target.as_posix()
        relative = os.path.relpath(repo / dest, (repo / out).parent).replace("\\", "/")
        token.attrSet(attr, quote(relative) + (f"#{fragment}" if fragment else ""))


def add_heading_ids(tokens) -> None:
    seen: dict[str, int] = {}
    for index, token in enumerate(tokens):
        if token.type == "heading_open":
            text = tokens[index + 1].content.lower()
            slug = re.sub(r"[^\w\- ]", "", text).strip().replace(" ", "-") or "muc"
            count = seen.get(slug, 0)
            seen[slug] = count + 1
            token.attrSet("id", f"{slug}-{count}" if count else slug)


def build_page(md: MarkdownIt, repo: Path, src: PurePosixPath, out: PurePosixPath,
               mapping: dict, for_pdf: bool) -> str:
    text = (repo / src).read_text(encoding="utf-8-sig")
    env: dict = {}
    tokens = md.parse(text, env)
    add_heading_ids(tokens)
    rewrite_links(tokens, repo, src, out, mapping, for_pdf)
    body = md.renderer.render(tokens, md.options, env)
    title = next((tokens[i + 1].content for i, t in enumerate(tokens)
                  if t.type == "heading_open"), src.stem)

    script = ""
    script_policy = "'none'"
    if 'class="mermaid"' in body:
        if not MERMAID_JS.is_file():
            sys.exit(f"Thiếu {MERMAID_JS}. Xem tools/README.md.")
        js = MERMAID_JS.read_text(encoding="utf-8").replace("</script", "<\\/script")
        script = (f"<script>{js}</script><script>mermaid.initialize({{startOnLoad:false}});"
                  "mermaid.run().finally(()=>document.body.dataset.ready='1');</script>")
        script_policy = "'unsafe-inline'"

    css = CSS + CHEATSHEET_CSS if repo == ROOT else CSS
    # CSP chặn mọi tài nguyên từ xa (một số bài bảo mật có URL mẫu độc hại).
    csp = (f"default-src 'none'; style-src 'unsafe-inline'; script-src {script_policy}; "
           "img-src data: 'self' file:")
    return (f'<!DOCTYPE html>\n<html lang="vi">\n<head>\n<meta charset="utf-8">\n{MARKER}\n'
            f'<meta http-equiv="Content-Security-Policy" content="{csp}">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f"<title>{html.escape(title)}</title>\n<style>{css}</style>\n</head>\n"
            f"<body>\n{body}{script}\n</body>\n</html>\n")


def remove_stale(repo: Path, mapping: dict) -> int:
    """Xóa đầu ra do script này tạo mà tệp nguồn không còn."""
    expected = {repo / (out.as_posix() + ".html") for out in mapping.values()}
    removed = 0
    # Repo mục lục chứa các repo giáo trình bên trong: chỉ được dọn trong cheatsheets/.
    base = repo / CHEATSHEETS if repo == ROOT else repo
    for page in base.glob("**/export/**/*.html"):
        if page not in expected and MARKER in page.read_text(encoding="utf-8")[:500]:
            page.with_suffix(".pdf").unlink(missing_ok=True)
            page.unlink()
            removed += 1
    return removed


def export_repo(repo: Path, browser_page) -> tuple[int, list[str]]:
    md = make_parser()
    mapping = plan(repo)
    failures = []
    for src, out in sorted(mapping.items()):
        base = repo / out.as_posix()
        base.parent.mkdir(parents=True, exist_ok=True)
        try:
            page_html = build_page(md, repo, src, out, mapping, for_pdf=False)
            Path(f"{base}.html").write_text(page_html, encoding="utf-8", newline="\n")
            if browser_page is not None:
                temp = Path(f"{base}.print.tmp.html")
                temp.write_text(build_page(md, repo, src, out, mapping, for_pdf=True), encoding="utf-8")
                try:
                    browser_page.goto(temp.as_uri(), wait_until="load")
                    if 'class="mermaid"' in page_html:
                        browser_page.wait_for_selector("body[data-ready]", timeout=30000)
                    browser_page.pdf(
                        path=f"{base}.pdf", format="A4", print_background=True,
                        margin={"top": "15mm", "bottom": "18mm", "left": "14mm", "right": "14mm"},
                        display_header_footer=True, header_template="<span></span>",
                        footer_template='<div style="font-size:8px;width:100%;text-align:center">'
                                        '<span class="pageNumber"></span> / '
                                        '<span class="totalPages"></span></div>',
                    )
                finally:
                    temp.unlink(missing_ok=True)
        except Exception as error:  # ghi lại và tiếp tục với tệp khác
            failures.append(f"{repo.name}/{src}: {error}")
    removed = remove_stale(repo, mapping)
    if removed:
        print(f"  đã xóa {removed} đầu ra cũ")
    return len(mapping), failures


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repos", nargs="*", help="một phần tên repo, hoặc cheatsheets; bỏ trống = tất cả")
    parser.add_argument("--no-pdf", action="store_true", help="chỉ tạo HTML")
    args = parser.parse_args()

    repos = sorted(p for p in ROOT.glob("*-master-curriculum") if (p / ".git").exists())
    if args.repos:
        repos = [r for r in repos if any(name in r.name for name in args.repos if name != CHEATSHEETS)]
    if (not args.repos or CHEATSHEETS in args.repos) and (ROOT / CHEATSHEETS).is_dir():
        repos.append(ROOT)
    if not repos:
        sys.exit("Không tìm thấy repo giáo trình nào.")

    def run(browser_page) -> int:
        all_failures = []
        for repo in repos:
            print(CHEATSHEETS if repo == ROOT else repo.name, flush=True)
            count, failures = export_repo(repo, browser_page)
            print(f"  {count} tệp, {len(failures)} lỗi", flush=True)
            all_failures += failures
        for failure in all_failures:
            print("LỖI", failure)
        return 1 if all_failures else 0

    if args.no_pdf:
        return run(None)

    from playwright.sync_api import sync_playwright

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge")  # dùng Edge có sẵn trên máy
        try:
            context = browser.new_context()
            # Không cho trang in gọi ra mạng.
            context.route(re.compile(r"^https?://"), lambda route: route.abort())
            return run(context.new_page())
        finally:
            browser.close()


if __name__ == "__main__":
    sys.exit(main())
