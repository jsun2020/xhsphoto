import asyncio
from playwright.async_api import async_playwright
from PIL import ImageFont
import os
import re

# --- Configuration & Constants ---
FONT_PATH = 'C:/Windows/Fonts/msyh.ttc'
BOLD_FONT_PATH = 'C:/Windows/Fonts/msyhbd.ttc'
if not os.path.exists(FONT_PATH):
    FONT_PATH = 'arial.ttf'
if not os.path.exists(BOLD_FONT_PATH):
    BOLD_FONT_PATH = FONT_PATH

LINE_SPACING = 16

COVER_BODY_TEXT_AREA = (60, 780, 810, 1104)
BODY_TEXT_AREA = (80, 80, 784, 1104)
BODY_FONT_SIZE = 32

# --- Start: Original PIL-based text measurement and splitting logic ---
# This logic is preserved as requested to keep the text pagination consistent.

def get_actual_line_height(font):
    bbox = font.getbbox("国")
    char_height = bbox[3] - bbox[1]
    return char_height + LINE_SPACING

def wrap_text_char_by_char(text, font, max_width):
    lines = []
    current_line = ""
    current_width = 0
    tokens = re.split(r'(<.*?>)', text)
    for token in tokens:
        if not token: continue
        if token.startswith('<') and token.endswith('>'):
            current_line += token
            continue
        for char in token:
            char_width = font.getbbox(char)[2]
            if current_width + char_width > max_width and current_line:
                lines.append(current_line)
                current_line = char
                current_width = char_width
            else:
                current_line += char
                current_width += char_width
    if current_line:
        lines.append(current_line)
    return lines

def get_text_height(text, font, max_width):
    line_height = get_actual_line_height(font)
    lines = wrap_text_char_by_char(text, font, max_width)
    return len(lines) * line_height

def split_cover_and_body(all_body_paragraphs, font, text_area_dims):
    max_width, max_height = text_area_dims
    cover_text = []
    remaining_text = []
    current_height = 0
    for i, paragraph in enumerate(all_body_paragraphs):
        para_height = get_text_height(paragraph, font, max_width)
        if current_height + para_height <= max_height:
            cover_text.append(paragraph)
            current_height += para_height
        else:
            remaining_text = all_body_paragraphs[i:]
            break
    if not remaining_text:
        remaining_text = []
    return "\n".join(cover_text), "\n".join(remaining_text)

def split_into_sentences(text):
    if not text: return []
    parts = re.split(r'([。！？.?!])', text)
    if parts[-1] == '': parts.pop()
    sentences = ["".join(parts[i:i+2]) for i in range(0, len(parts), 2)]
    return [s for s in sentences if s]

def split_text_into_pages(text, font, text_area_dims):
    if not text: return []
    max_width, max_height = text_area_dims
    pages = []
    paragraphs = text.split('\n')
    current_page = []
    current_height = 0
    for paragraph in paragraphs:
        if not paragraph.strip(): continue
        para_height = get_text_height(paragraph, font, max_width)
        if current_height + para_height <= max_height:
            current_page.append(paragraph)
            current_height += para_height
        else:
            if not current_page and para_height > max_height:
                sentences = split_into_sentences(paragraph)
                sentence_page = []
                sentence_height = 0
                for sentence in sentences:
                    sent_height = get_text_height(sentence, font, max_width)
                    if sentence_height + sent_height <= max_height:
                        sentence_page.append(sentence)
                        sentence_height += sent_height
                    else:
                        if sentence_page: pages.append("".join(sentence_page))
                        sentence_page = [sentence]
                        sentence_height = sent_height
                if sentence_page: current_page = sentence_page; current_height = sentence_height
            else:
                if current_page: pages.append("\n".join(current_page))
                current_page = [paragraph]
                current_height = para_height
    if current_page: pages.append("\n".join(current_page))
    return pages

# --- End: Original PIL-based text measurement and splitting logic ---


# --- Start: New Playwright-based rendering logic (Adapter) ---

def text_to_html(text):
    """Convert your styled text to HTML based on the provided example."""
    html = text
    html = html.replace('<RED>', '<span style="color: #FF0000;">')
    html = html.replace('</RED>', '</span>')
    html = html.replace('<BOLD>', '<strong>')
    html = html.replace('</BOLD>', '</strong>')
    html = html.replace('<VIEWPOINT>', '<div style="margin: 20px 0; font-style: italic;">')
    html = html.replace('</VIEWPOINT>', '</div>')
    html = html.replace('SOP', '<strong>SOP</strong>')
    paragraphs = html.split('\n')
    html = ''.join([f'<p>{p}</p>' for p in paragraphs if p.strip()])
    return html

def generate_cover_html(body_text, title, avatar_path):
    # Using absolute path for avatar to be safe
    avatar_abs_path = os.path.abspath(avatar_path)
    return f"""
    <!DOCTYPE html><html><head><meta charset="UTF-8"><style>
        body {{ width: 1080px; height: 1920px; margin: 0; padding: 0; font-family: 'Microsoft YaHei', sans-serif; background: #fff; }}
        .container {{ width: 100%; height: 100%; position: relative; background-image: url('file://{os.path.abspath('template/Cover_template.png')}'); background-size: cover; }}
        .avatar {{ position: absolute; top: 205px; left: 75px; width: 245px; height: 245px; border-radius: 20px; background: url('file://{avatar_abs_path}') center/cover; }}
        .title {{ position: absolute; top: 515px; left: 60px; right: 108px; font-size: 68px; font-weight: bold; text-transform: uppercase; color: #000; }}
        .body {{ position: absolute; top: 780px; left: 60px; right: 54px; font-size: 32px; line-height: 1.8; text-align: justify; color: #333; }}
    </style></head><body><div class="container">
        <div class="avatar"></div>
        <div class="title">{title}</div>
        <div class="body">{text_to_html(body_text)}</div>
    </div></body></html>
    """

def generate_body_html(text):
    return f"""
    <!DOCTYPE html><html><head><meta charset="UTF-8"><style>
        body {{ width: 1080px; height: 1920px; margin: 0; padding: 0; font-family: 'Microsoft YaHei', sans-serif; background: #fff; box-sizing: border-box; }}
        .container {{ width: 100%; height: 100%; position: relative; background-image: url('file://{os.path.abspath('template/body_template.png')}'); background-size: cover; }}
        .content {{ position: absolute; top: 80px; left: 80px; right: 80px; bottom: 80px; font-size: 32px; line-height: 1.8; text-align: justify; color: #333; }}
        p {{ margin: 0 0 16px 0; }}
    </style></head><body><div class="container">
        <div class="content">{text_to_html(text)}</div>
    </div></body></html>
    """

def generate_back_cover_html(name, keyword, avatar_path):
    return f"""
    <!DOCTYPE html><html><head><meta charset="UTF-8"><style>
        body {{ width: 1080px; height: 1920px; margin: 0; padding: 0; font-family: 'Microsoft YaHei', sans-serif; background: #fff; }}
        .container {{ width: 100%; height: 100%; position: relative; background-image: url('file://{os.path.abspath('template/Back_cover_template.png')}'); background-size: cover; }}
        .main-text {{ position: absolute; top: 885px; left: 87px; right: 87px; font-size: 68px; font-weight: bold; color: #88a200; text-align: left; }}
        .sub-text {{ position: absolute; top: 1096px; left: 87px; font-size: 32px; color: #bf6271; text-align: left; }}
    </style></head><body><div class="container">
        <div class="main-text">{name}总讲{keyword}</div>
        <div class="sub-text">一起共同用{keyword}建设高效组织</div>
    </div></body></html>
    """

async def render_html_and_screenshot(html_content, output_path):
    """Capture screenshot using Playwright based on the provided example."""
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={'width': 1080, 'height': 1920})
        await page.set_content(html_content)
        await page.wait_for_load_state('networkidle')
        await page.screenshot(path=output_path)
        await browser.close()
        print(f"Generated: {output_path}")

# --- End: New Playwright-based rendering logic ---
