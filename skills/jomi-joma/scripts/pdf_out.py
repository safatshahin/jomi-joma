#!/usr/bin/env python3
"""Turn one of this skill's HTML files into a PDF with correct Bengali.

    pdf_out.py sheet.html            -> sheet.pdf
    pdf_out.py sheet.html out.pdf

Also used by farayez_sheet.py --pdf and render_document.py --pdf.

Bengali needs a real text-shaping engine, so the PDF is printed by a browser
engine that is already on the machine: Chrome, Chromium, Edge or Brave in
headless mode; failing that the WeasyPrint library; failing that LibreOffice.
The Noto Sans Bengali font bundled in assets/fonts (SIL Open Font License) is
embedded, so the result does not depend on installed fonts or on the network.
If none of the three is available the function says so and the HTML remains:
open it in any browser and choose Print > Save as PDF.
"""
import base64
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "assets", "fonts")
BROWSERS = [
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
    "chrome", "microsoft-edge", "msedge", "brave-browser",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
]


def _font_css():
    css = []
    for weight, name in ((400, "NotoSansBengali-Regular.woff2"),
                         (700, "NotoSansBengali-Bold.woff2")):
        path = os.path.join(FONTS, name)
        if os.path.exists(path):
            with open(path, "rb") as fh:
                b64 = base64.b64encode(fh.read()).decode("ascii")
            for family in ("Noto Sans Bengali", "Noto Serif Bengali"):
                css.append("@font-face{font-family:'%s';font-weight:%d;"
                           "src:url(data:font/woff2;base64,%s) format('woff2')}"
                           % (family, weight, b64))
    return "".join(css)


def _prepared(html_text):
    """Self-contained copy: bundled font embedded, no network needed."""
    html_text = re.sub(r'<link rel="stylesheet"[^>]*fonts\.googleapis[^>]*>', "", html_text)
    css = _font_css()
    if css and "<style>" in html_text:
        html_text = html_text.replace("<style>", "<style>" + css, 1)
    return html_text


def _find_browser():
    for b in BROWSERS:
        path = b if os.path.isabs(b) and os.path.exists(b) else shutil.which(b)
        if path:
            return path
    return None


def html_to_pdf(html_path, pdf_path=None):
    """Returns (pdf_path, engine) or (None, reason)."""
    pdf_path = os.path.abspath(pdf_path or os.path.splitext(html_path)[0] + ".pdf")
    with open(html_path, encoding="utf-8") as fh:
        text = _prepared(fh.read())
    tmpdir = tempfile.mkdtemp(prefix="jomi-pdf-")
    tmp_html = os.path.join(tmpdir, "page.html")
    with open(tmp_html, "w", encoding="utf-8") as fh:
        fh.write(text)
    tried = []
    try:
        browser = _find_browser()
        if browser:
            cmd = [browser, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                   "--print-to-pdf=" + pdf_path,
                   "--user-data-dir=" + os.path.join(tmpdir, "profile")]
            if hasattr(os, "geteuid") and os.geteuid() == 0:
                cmd.append("--no-sandbox")
            cmd.append("file://" + tmp_html.replace(os.sep, "/"))
            try:
                if os.path.exists(pdf_path):
                    os.remove(pdf_path)
                subprocess.run(cmd, capture_output=True, timeout=120)
                if os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 1000:
                    return pdf_path, "browser"
            except (OSError, subprocess.SubprocessError) as e:
                tried.append(f"browser: {e}")
            tried.append("browser found but it produced no PDF")
        try:
            import weasyprint  # optional
            weasyprint.HTML(filename=tmp_html).write_pdf(pdf_path)
            return pdf_path, "weasyprint"
        except ImportError:
            pass
        except Exception as e:                      # noqa: BLE001
            tried.append(f"weasyprint: {e}")
        office = shutil.which("soffice") or shutil.which("libreoffice")
        if office:
            try:
                subprocess.run([office, "--headless", "--convert-to",
                                "pdf:writer_web_pdf_Export", "--outdir", tmpdir, tmp_html],
                               capture_output=True, timeout=180)
                made = os.path.join(tmpdir, "page.pdf")
                if os.path.exists(made):
                    shutil.move(made, pdf_path)
                    return pdf_path, "libreoffice (layout is plainer than a browser's)"
            except (OSError, subprocess.SubprocessError) as e:
                tried.append(f"libreoffice: {e}")
        return None, ("no PDF engine found (Chrome, Chromium, Edge, WeasyPrint or "
                      "LibreOffice)" + ("; " + "; ".join(tried) if tried else ""))
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def report(html_path, pdf_path=None):
    """Print the outcome in the same style as the other scripts."""
    try:
        got, how = html_to_pdf(html_path, pdf_path)
    except OSError as e:
        got, how = None, str(e)
    if got:
        print(f"Wrote {got}  (PDF via {how})")
    else:
        print(f"No PDF written: {how}. The HTML is complete: open it in any "
              "browser and choose Print > Save as PDF.")
    return got


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    if not os.path.exists(sys.argv[1]):
        sys.exit(f"Input problem: cannot read {sys.argv[1]}")
    sys.exit(0 if report(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None) else 1)
