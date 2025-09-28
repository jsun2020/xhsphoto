import os
import json
import base64
import re
import asyncio
from pathlib import Path
from jinja2 import Template
from playwright.async_api import async_playwright
from llm_handler import get_name_and_keyword

class XHSTemplateGenerator:
    """Generates social media images by rendering HTML templates with Playwright."""
    
    def __init__(self, config_path='config.json'):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        self.output_dir = 'output'
        Path(self.output_dir).mkdir(exist_ok=True)
        
        # Template dimensions - FIXED HEIGHT
        self.width = 864
        self.height = 1152  # Changed back to 1152 to match original templates
    
    def image_to_base64(self, image_path):
        """Convert image to base64 for embedding in HTML."""
        if os.path.exists(image_path):
            try:
                with open(image_path, 'rb') as f:
                    return f"data:image/png;base64,{base64.b64encode(f.read()).decode()}"
            except Exception as e:
                print(f"Error reading image {image_path}: {e}")
        return ""
    
    def process_text_styling(self, text):
        """Converts text with pre-existing style tags into HTML."""
        if not text:
            return ""
        
        # IMPORTANT: Convert newlines to <br> FIRST before escaping
        html_text = text.replace('\n', '<br>')
        
        # Then escape HTML special characters (but not our <br> tags)
        html_text = html_text.replace('&', '&amp;')
        
        # Handle the custom tags
        html_text = html_text.replace('<RED>', '<span class="golden">')
        html_text = html_text.replace('</RED>', '</span>')
        html_text = html_text.replace('<BOLD>', '<span class="bold">')
        html_text = html_text.replace('</BOLD>', '</span>')
        html_text = html_text.replace('<VIEWPOINT>', '<div class="viewpoint">')
        html_text = html_text.replace('</VIEWPOINT>', '</div>')

        # Special handling for SOP keyword
        html_text = re.sub(r'\bSOP\b', '<span class="sop">SOP</span>', html_text)
        html_text = re.sub(
            r'([^\s<])([。！？：；，、）》】）])',
            r'\1&#8288;\2',
            html_text
        )
        return html_text

    def generate_cover_html(self, title, body_text, avatar_path, font_path, line_height):
        """Generate cover page HTML - working correctly, no changes needed."""
        avatar_base64 = self.image_to_base64(avatar_path)
        processed_body = self.process_text_styling(body_text)
        
        html_template = """
        <!DOCTYPE html><html><head><meta charset="UTF-8"><style>
            @font-face { font-family: 'AppCN'; src: url('file://{{ font_path }}') format('opentype'); }
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { width: 864px; height: 1152px; font-family: 'AppCN', sans-serif; background: white; position: relative; overflow: hidden; }
            .gradient-header { position: absolute; top: 0; left: 0; right: 0; height: 350px; background: linear-gradient(180deg, #a8d8d0 0%, rgba(245, 163, 163, 0.8) 100%); z-index: 0; }
            .avatar-container { position: absolute; top: 205px; left: 75px; width: 245px; height: 245px; border-radius: 20px; overflow: hidden; background: #f5f5f5; z-index: 10; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
            .avatar-img { width: 100%; height: 100%; object-fit: cover; }
            .title { position: absolute; top: 515px; left: 60px; width: 696px; font-size: 68px; font-weight: 900; color: #000000; line-height: 1.2; text-transform: uppercase; letter-spacing: -1px; }
            .body-text { position: absolute; top: 780px; left: 60px; width: 750px; font-size: 32px; color: #333333; line-height: {{ line_height }}px; text-align: left; word-break: break-word; line-break: anywhere; letter-spacing: 0.5px; white-space: pre-wrap; }
            .golden { color: #FF0000; font-weight: 500; }
            .bold { font-weight: 700; color: #000000; }
            .sop { font-weight: 700; color: #000000; }
            .viewpoint { display: block; margin-top: 20px; font-style: italic; color: #555555; }
            .comment-section { position: absolute; left: 57px; top: 723px; width: 753px; height: 48px; font-size: 24px; color: #999999; display: flex; align-items: center; gap: 10px; }
            .comment-icon { width: 24px; height: 24px; fill: #999999; }
        </style></head><body>
            <div class="gradient-header"></div>
            <div class="avatar-container"><img src="{{ avatar_data }}" class="avatar-img" alt="Avatar"></div>
            <div class="title">{{ title }}</div>
            <div class="body-text">{{ body_content|safe }}</div>
            <div class="comment-section"><svg class="comment-icon" viewBox="0 0 24 24"><path d="M20 2H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h14l4 4V4c0-1.1-.9-2-2-2z"/></svg><span>Add comment</span></div>
        </body></html>
        """
        return Template(html_template).render(title=title, body_content=processed_body, avatar_data=avatar_base64, font_path=font_path, line_height=line_height)

    def generate_body_html(self, body_text, font_path, line_height):
        """Generate body page HTML - simplified version without red circles."""
        
        processed_text = self.process_text_styling(body_text)
        
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                @font-face { font-family: 'AppCN'; src: url('file://{{ font_path }}') format('opentype'); }
                * { margin: 0; padding: 0; box-sizing: border-box; }
                body { 
                    width: 864px; 
                    height: 1152px; 
                    font-family: 'AppCN', sans-serif; 
                    background: white; 
                    position: relative;
                    overflow: hidden;
                }
                .container {
                    padding: 80px;
                    height: 100%;
                    box-sizing: border-box;
                }
                .content {
                    font-size: 32px;
                    color: #333333;
                    line-height: {{ line_height }}px;
                    text-align: justify;                 
                    text-justify: inter-ideograph;
                    letter-spacing: 0.5px;
                    white-space: pre-wrap;
                    word-break: break-word;                        
                    line-break: anywhere;    
                         
                }
                .golden { color: #FF0000; font-weight: 500; }
                .bold { font-weight: 700; color: #000000; }
                .sop { font-weight: 700; color: #000000; }
                .viewpoint { display: block; margin: 24px 0; font-style: italic; color: #555555; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="content">{{ content|safe }}</div>
            </div>
        </body>
        </html>
        """
        
        return Template(html_template).render(content=processed_text, font_path=font_path, line_height=line_height)

    def generate_back_cover_html(self, name, keyword, portrait_path, font_path):
        """Generate back cover HTML - Final version with divider line and footer text."""
        
        portrait_base64 = self.image_to_base64(portrait_path)
        
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                @font-face { font-family: 'AppCN'; src: url('file://{{ font_path }}') format('opentype'); }
                * { margin: 0; padding: 0; box-sizing: border-box; }
                body {
                    width: 864px;
                    height: 1152px;
                    font-family: 'AppCN', sans-serif;
                    background: #e8e8d8;
                    position: relative;
                }
                
                .portrait-main {
                    position: absolute;
                    top: 257px;
                    left: 102px;
                    width: 691px;
                    height: 582px;
                    z-index: 10;
                }
                
                .portrait-shadow {
                    position: absolute;
                    top: 225px;
                    left: 70px;
                    width: 691px;
                    height: 582px;
                    z-index: 9;
                }
                
                .main-text {
                    position: absolute;
                    top: 885px;
                    left: 87px;
                    width: 677px;
                    font-size: 68px;
                    font-weight: 900;
                    color: #88a200;
                    text-align: left;
                }
                
                /* Divider line as requested */
                .divider-line {
                    position: absolute;
                    left: 39px;
                    top: 975px;
                    width: 786px; /* 825 - 39 */
                    height: 2px;
                    background-color: rgb(196, 194, 181);
                }

                /* 'Follow me' text box as requested */
                .footer-text {
                    position: absolute;
                    left: 63px;
                    top: 975px;
                    width: 337px; /* 400 - 63 */
                    height: 49px; /* 1024 - 975 */
                    font-size: 28px;
                    color: #bf6271;
                    font-weight: 500;
                    display: flex;
                    align-items: center;
                }

                .sub-text {
                    position: absolute;
                    top: 1035px;
                    left: 87px;
                    font-size: 32px;
                    color: #bf6271;
                    font-weight: 500;
                }
                .header-text {
                    position: absolute;
                    left: 67px;
                    top: 47px;
                    width: 633px;
                    height: 121px;
                    font-weight: bold;
                    font-size: 48px;
                    color: rgb(136, 162, 0);
                    text-align: center;
                    line-height: 1.5;
                }
                 /* --- hamburger icon --- */
                .hamburger{
                    position:absolute; top: 36px; right: 36px;
                    width: 44px; height: 32px;
                    display:flex; flex-direction:column; justify-content:space-between;
                    z-index: 60; opacity:.9;
                }
                .hamburger i{ display:block; height:3px; background:#6f6f6f; border-radius:2px; }

                /* --- player-like frame for portrait --- */
                .player-frame{
                    position:absolute; top:257px; left:102px;      /* 与原 portrait-main 坐标一致 */
                    width:691px; height:582px; z-index:10;
                    background:#fff; border:3px solid #e5e5e0; border-radius:8px;
                    box-shadow:0 4px 12px rgba(0,0,0,.10);
                    overflow: hidden;
                    box-sizing: border-box;
                }
                .player-frame .bar{
                    position:absolute; top:44px; left:12px;
                    background:#82b83d; border-radius:4px;
                }
                .player-frame img{
                    position:absolute; left:12px; right:12px; top:44px; bottom:12px;
                    width: calc(100% - 24px);
                    height: calc(100% - 56px);
                    object-fit: contain;
                    background:#fff;
                    border-radius:6px;
                    display:block;
                }
                .player-frame .tri{ position:absolute; bottom:18px; width:0; height:0; border-style:solid; }
                .player-frame .tri.left{ left:8px;  border-width:8px 10px 8px 0;  border-color:transparent #222 transparent transparent; }
                .player-frame .tri.right{ right:8px; border-width:8px 0 8px 10px; border-color:transparent transparent transparent #222; }

            </style>
        </head>
        <body>
            <div class="hamburger" aria-hidden="true"><i></i><i></i><i></i></div>
            <div class="header-text">帮助老板们从 1-10 <br> 打造自运转团队</div>
            <img src="{{ portrait_data }}" class="portrait-shadow" alt="Portrait Shadow">
            <div class="player-frame">
                <div class="bar"></div>
                <img src="{{ portrait_data }}" alt="Portrait">
                <b class="tri left"></b>
                <b class="tri right"></b>
            </div>
            <div class="main-text">{{ name }}总讲{{ keyword }}</div>
            <div class="divider-line"></div>
            <div class="footer-text">关注我</div>
            <div class="sub-text">一起共同用{{ keyword }}建设高效组织</div>
        </body>
        </html>
        """
        
        return Template(html_template).render(
            name=name,
            keyword=keyword,
            portrait_data=portrait_base64,
            font_path=font_path
        )

    async def capture_screenshot(self, html_content, output_path):
        """Capture screenshot using Playwright."""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True, args=['--disable-blink-features=AutomationControlled'])
            context = await browser.new_context(viewport={'width': self.width, 'height': self.height}, device_scale_factor=1)
            page = await context.new_page()
            await page.set_content(html_content, wait_until='networkidle')
            await page.evaluate('() => document.fonts.ready')
            await page.screenshot(path=output_path, full_page=False, clip={'x': 0, 'y': 0, 'width': self.width, 'height': self.height})
            await browser.close()
            print(f"Generated: {output_path}")

    async def generate_from_processed_data(self, title, cover_body, body_pages, line_height, font_path, name, core_keyword):
        """Generate all pages from pre-processed data."""
        print("Generating cover...")
        cover_html = self.generate_cover_html(title, cover_body, self.config.get('character_portrait_path', 'template/people.png'), font_path=font_path, line_height=line_height)
        await self.capture_screenshot(cover_html, os.path.join(self.output_dir, 'sop_1.png'))
        
        for i, page_text in enumerate(body_pages, start=2):
            print(f"Generating page {i}...")
            body_html = self.generate_body_html(page_text, font_path=font_path, line_height=line_height)
            await self.capture_screenshot(body_html, os.path.join(self.output_dir, f'sop_{i}.png'))
        
        print("Generating back cover...")
        back_cover_html = self.generate_back_cover_html(name, core_keyword, self.config.get('character_portrait_path', 'template/people.png'), font_path=font_path)
        await self.capture_screenshot(back_cover_html, os.path.join(self.output_dir, f'sop_{len(body_pages) + 2}.png'))
        
        print(f"\nImage generation complete! Total pages: {len(body_pages) + 2}")