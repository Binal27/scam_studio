from __future__ import annotations
import json
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, select_autoescape
from playwright.sync_api import sync_playwright
from studio.schemas import AdaptedContent

ROOT = Path(__file__).parent
TEMPLATE_DIR = ROOT / "templates"
OUTPUT_DIR = ROOT.parent / "outputs"


def _font_path(language: str) -> str:
    candidates = {
        "hi": "NotoSansDevanagari-Regular.ttf",
        "mr": "NotoSansDevanagari-Regular.ttf",
        "ta": "NotoSansTamil-Regular.ttf",
        "bn": "NotoSansBengali-Regular.ttf",
        "en": "NotoSans-Regular.ttf",
    }
    path = ROOT.parent / "fonts" / candidates.get(language, "NotoSans-Regular.ttf")
    return str(path.resolve()).replace("\\", "/")


def render_carousel(content: AdaptedContent, output_dir: str | Path | None = None) -> list[str]:
    out = Path(output_dir or OUTPUT_DIR) / "carousel"
    out.mkdir(parents=True, exist_ok=True)
    env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)),
                      autoescape=select_autoescape(["html"]))
    template = env.get_template("carousel.html")
    paths = []
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        for i, slide in enumerate(content.carousel_slides, 1):
            html = template.render(font_path=_font_path(content.language),
                                   number=i, total=len(content.carousel_slides), text=slide)
            page.set_content(html, wait_until="load")
            target = out / f"slide_{i:02d}.png"
            page.screenshot(path=str(target), full_page=True)
            paths.append(str(target))
        browser.close()
    return paths


def render_poster(content: AdaptedContent, output_dir: str | Path | None = None) -> str:
    out = Path(output_dir or OUTPUT_DIR)
    out.mkdir(parents=True, exist_ok=True)
    env = Environment(loader=FileSystemLoader(str(TEMPLATE_DIR)),
                      autoescape=select_autoescape(["html"]))
    template = env.get_template("poster.html")
    html = template.render(font_path=_font_path(content.language),
                           title=content.poster_title, points=content.poster_points,
                           action=content.one_action)
    target = out / "poster.png"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350})
        page.set_content(html, wait_until="load")
        page.screenshot(path=str(target), full_page=True)
        pdf_target = out / "poster_a4.pdf"
        page.pdf(path=str(pdf_target), format="A4", print_background=True,
                 prefer_css_page_size=True)
        browser.close()
    return str(target)


def write_alt_text(content: AdaptedContent, output_dir: str | Path | None = None) -> str:
    out = Path(output_dir or OUTPUT_DIR)
    out.mkdir(parents=True, exist_ok=True)
    target = out / "alt_text.json"
    target.write_text(json.dumps({
        "language": content.language,
        "audience": content.audience,
        "alt_text": content.alt_text,
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(target)
