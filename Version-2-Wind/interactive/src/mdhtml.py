"""Markdown to HTML for project documents shown in the page. Local pictures are embedded, headings move down, relative links become plain text."""
import base64, io, os, re
from markdown_it import MarkdownIt
from collect import path, warn
def slug(s): return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
def section(p, heading, **k):
    m = re.search(rf"^## {re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", open(path(p), encoding="utf-8").read(), re.S | re.M)
    if not m: raise SystemExit(f"BUILD STOPPED: {p} has no section '{heading}'")
    return render(p, src=re.split(r"^Sources: ", m.group(1), flags=re.M)[0], **k)
def rows(p, heading, src=None):
    """First table below a heading as a list of rows of markdown cells, header first."""
    src = src or open(path(p), encoding="utf-8").read(); m = re.search(rf"^##+ {re.escape(heading)}[^\n]*\n(.*?)(?=^## |\Z)", src, re.S | re.M); L = []
    if not m: raise SystemExit(f"BUILD STOPPED: {p} has no section '{heading}'")
    for l in m.group(1).splitlines():
        if l.startswith("|"): L.append([c.strip() for c in l.strip().strip("|").split("|")])
        elif L: break
    if len(L) < 3: raise SystemExit(f"BUILD STOPPED: no table below '{heading}' in {p}")
    return [L[0]] + L[2:]
def inline(s):
    h = MarkdownIt("commonmark", {"html": False}).renderInline(s); h = re.sub(r'<a href="(?!http)[^"]*">(.*?)</a>', r"\1", h); return h.replace("<a ", '<a target="_blank" rel="noreferrer" ')
def table(R, cls="", mark=None):
    """HTML table; every cell carries its column name, so that narrow screens can stack the cells. mark(row) gives a class for the row."""
    hd = [inline(c) for c in R[0]]; plain = [re.sub("<[^>]+>", "", c) for c in hd]; o = f'<table class="{cls}"><thead><tr>' + "".join(f"<th>{c}</th>" for c in hd) + "</tr></thead><tbody>"
    for r in R[1:]: k = mark(r) if mark else ""; o += "<tr" + (f' class="{k}"' if k else "") + ">" + "".join(f'<{"th" if i == 0 else "td"} data-l="{plain[i]}">{inline(c)}</{"th" if i == 0 else "td"}>' for i, c in enumerate(r)) + "</tr>"
    return o + "</tbody></table>"
def render(p, shift=2, drop_title=True, width=1100, src=None):
    md = MarkdownIt("commonmark", {"html": False}).enable("table"); src = open(path(p), encoding="utf-8").read() if src is None else src; base = os.path.dirname(path(p)); tk = md.parse(src); out = []; skip = plain = False
    for i, t in enumerate(tk):
        if t.type == "heading_open" and t.tag == "h1" and drop_title: skip = True
        if not skip:
            if t.type in ("heading_open", "heading_close"): t.tag = "h" + str(min(6, int(t.tag[1]) + shift))
            for c in t.children or []:
                if c.type == "image":
                    f = os.path.normpath(os.path.join(base, c.attrs["src"]))
                    if os.path.exists(f): c.attrs["src"] = image(f, width); c.attrs["loading"] = "lazy"
                    else: raise SystemExit(f"BUILD STOPPED: picture {c.attrs['src']} in {p} is missing")
                if c.type == "link_open" and not str(c.attrs.get("href", "")).startswith("http"): c.type, c.tag, c.attrs = "plain_open", "span", {}; plain = True
                elif c.type == "link_close" and plain: c.type, c.tag = "plain_close", "span"; plain = False
                if c.type == "link_open": c.attrs["rel"] = "noreferrer"; c.attrs["target"] = "_blank"
            out.append(t)
        if t.type == "heading_close" and skip: skip = False
    h = md.renderer.render(out, md.options, {}); return h.replace("<table>", '<div class="scroll"><table>').replace("</table>", "</table></div>")
def image(f, width=1100):
    from PIL import Image
    if f.lower().endswith(".svg"): return "data:image/svg+xml;base64," + base64.b64encode(open(f, "rb").read()).decode()
    im = Image.open(f); im = im.convert("RGB")
    if im.width > width: im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "WEBP", quality=82); return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
