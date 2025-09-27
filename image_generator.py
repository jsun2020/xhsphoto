import os
import json
import base64
import re
import asyncio
from pathlib import Path
from jinja2 import Template
from playwright.async_api import async_playwright

class XHSTemplateGenerator:
    """Generates social media images by rendering HTML templates with Playwright."""
    
    def __init__(self, config_path='config.json'):
        with open(config_path, 'r', encoding='utf-8') as f:
            self.config = json.load(f)
        
        self.output_dir = 'output'
        Path(self.output_dir).mkdir(exist_ok=True)
        
        # Template dimensions from your example
        self.width = 864
        self.height = 1152
    
    def image_to_base64(self, image_path):
        """Convert image to base64 for embedding in HTML."""
        if os.path.exists(image_path):
            try:
                with open(image_path, 'rb') as f:
                    return f"data:image/png;base64,{base64.b64encode(f.read()).decode()}"
            except Exception as e:
                print(f"Error reading image {image_path}: {e}")
        return ""
    
    def process_text_styling(self, text, golden_sentences, bold_phrases, viewpoint_statements):
        """Process text with styling markers to HTML."""
        if not text:
            return ""
        
        # Escape HTML special characters first
        html_text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
        
        # Apply viewpoint styling
        for statement in viewpoint_statements:
            if statement and statement in html_text:
                html_text = html_text.replace(statement, f'<div class="viewpoint">{statement}</div>')
        
        # Apply bold styling
        for phrase in bold_phrases:
            if phrase and phrase in html_text:
                html_text = html_text.replace(phrase, f'<span class="bold">{phrase}</span>')
        
        # Apply red (golden) styling
        for sentence in golden_sentences:
            if sentence and sentence in html_text:
                html_text = html_text.replace(sentence, f'<span class="golden">{sentence}</span>')
        
        # Special handling for SOP keyword
        html_text = re.sub(r'\bSOP\b', '<span class="sop">SOP</span>', html_text)
        
        # Convert newlines to paragraphs for better flow control
        paragraphs = html_text.split('\n')
        html_text = ''.join([f'<p>{p.strip()}</p>' for p in paragraphs if p.strip()])
        
        return html_text

    def generate_cover_html(self, title, body_text, avatar_path, golden_sentences=[], bold_phrases=[], viewpoint_statements=[]):
        avatar_base64 = self.image_to_base64(avatar_path)
        processed_body = self.process_text_styling(body_text, golden_sentences, bold_phrases, viewpoint_statements)
        html_template = """
        <!DOCTYPE html><html><head><meta charset="UTF-8"><style>
            @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;700;900&display=swap');
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { width: 864px; height: 1152px; font-family: 'Noto Sans SC', 'Microsoft YaHei', sans-serif; background: white; position: relative; overflow: hidden; }
            .gradient-header { position: absolute; top: 0; left: 0; right: 0; height: 350px; background: linear-gradient(180deg, #a8d8d0 0%, rgba(245, 163, 163, 0.8) 100%); z-index: 0; }
            .avatar-container { position: absolute; top: 205px; left: 75px; width: 245px; height: 245px; border-radius: 20px; overflow: hidden; background: #f5f5f5; z-index: 10; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
            .avatar-img { width: 100%; height: 100%; object-fit: cover; }
            .title { position: absolute; top: 515px; left: 60px; width: 696px; font-size: 68px; font-weight: 900; color: #000000; line-height: 1.2; text-transform: uppercase; letter-spacing: -1px; }
            .body-text { position: absolute; top: 780px; left: 60px; width: 750px; font-size: 32px; color: #333333; line-height: 48px; text-align: justify; letter-spacing: 0.5px; }
            .golden, .bold, .sop { font-weight: 700; } .golden { color: #FF0000; }                 .viewpoint {
                    display: block;
                    margin-top: 20px;
                    font-style: italic;
                    color: #555555;
                }
                .comment-section {
                    position: absolute;
                    bottom: 40px;
                    right: 60px;
                    width: 750px; /* Match body text width */
                    font-size: 24px;
                    color: #999999;
                    display: flex;
                    align-items: center;
                    justify-content: flex-end; /* Align to the right */
                    gap: 10px;
                }
            .comment-icon { width: 24px; height: 24px; fill: #999999; }
        </style></head><body>
            <div class="gradient-header"></div>
            <div class="avatar-container"><img src="{{ avatar_data }}" class="avatar-img" alt="Avatar"></div>
            <div class="title">{{ title }}</div>
            <div class="body-text">{{ body_content|safe }}</div>
            <div class="comment-section"><svg class="comment-icon" viewBox="0 0 24 24"><path d="M20 2H4c-1.1 0-2 .9-2 2v12c0 1.1.9 2 2 2h14l4 4V4c0-1.1-.9-2-2-2z"/></svg><span>Add comment</span></div>
        </body></html>
        """
        return Template(html_template).render(title=title, body_content=processed_body, avatar_data=avatar_base64)

    def generate_body_html(self, body_text, golden_sentences=[], bold_phrases=[], viewpoint_statements=[]):
        """Generate body page HTML matching the content template"""
        
        processed_text = self.process_text_styling(body_text, golden_sentences, bold_phrases, viewpoint_statements)
        
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;700&display=swap');
                
                * {
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }
                
                body {
                    width: 864px;
                    height: 1152px;
                    font-family: 'Noto Sans SC', 'Microsoft YaHei', sans-serif;
                    background: white;
                    position: relative;
                }
                
                .container {
                    padding: 80px;
                    height: 100%;
                    display: flex;
                    flex-direction: column;
                }
                
                .content {
                    font-size: 32px;
                    color: #333333;
                    line-height: 54px;
                    text-align: justify;
                    letter-spacing: 0.5px;
                }
                
                /* Red circles for numbered items */
                .number-marker {
                    display: inline-block;
                    width: 36px;
                    height: 36px;
                    background: white;
                    border: 2px solid #FF0000;
                    border-radius: 50%;
                    text-align: center;
                    line-height: 32px;
                    color: #FF0000;
                    font-weight: bold;
                    margin-right: 10px;
                    font-size: 24px;
                }
                
                .list-item {
                    margin-bottom: 24px;
                    display: flex;
                    align-items: flex-start;
                }
                
                .list-content {
                    flex: 1;
                }
                
                /* Styling classes */
                .golden {
                    color: #FF0000;
                    font-weight: 500;
                }
                
                .bold {
                    font-weight: 700;
                    color: #000000;
                }
                
                .sop {
                    font-weight: 700;
                    color: #000000;
                }
                
                .viewpoint {
                    display: block;
                    margin: 24px 0;
                    font-style: italic;
                    color: #555555;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="content">{{ content|safe }}</div>
            </div>
        </body>
        </html>
        """
        
        # Process numbered lists with red circles
        processed_text = re.sub(
            r'^(\d+)\.\s*',
            r'<div class="list-item"><span class="number-marker">\1</span><div class="list-content">',
            processed_text,
            flags=re.MULTILINE
        )
        processed_text = re.sub(
            r'(<div class="list-item">.*?</div>)(?=<br>|$)',
            r'\1</div>',
            processed_text
        )
        
        template = Template(html_template)
        return template.render(content=processed_text)

    def generate_back_cover_html(self, name, keyword, portrait_path):
        """Generate back cover HTML matching the template"""
        
        portrait_base64 = self.image_to_base64(portrait_path)
        
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                @import url('https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@400;700;900&display=swap');
                
                * {
                    margin: 0;
                    padding: 0;
                    box-sizing: border-box;
                }
                
                body {
                    width: 864px;
                    height: 1152px;
                    font-family: 'Noto Sans SC', 'Microsoft YaHei', sans-serif;
                    background: #e8e8d8;
                    position: relative;
                    display: flex;
                    flex-direction: column;
                    align-items: center;
                    justify-content: center;
                }
                
                /* Portrait frames */
                .portrait-container {
                    position: relative;
                    width: 640px;
                    height: 516px;
                    margin-bottom: 80px;
                }
                
                .portrait-frame-back {
                    position: absolute;
                    top: 0;
                    left: -47px;
                    width: 638px;
                    height: 509px;
                    background: white;
                    border-radius: 8px;
                    box-shadow: 0 4px 20px rgba(0,0,0,0.1);
                }
                
                .portrait-frame-front {
                    position: absolute;
                    top: 66px;
                    left: 0;
                    width: 640px;
                    height: 516px;
                    background: white;
                    border-radius: 8px;
                    overflow: hidden;
                    box-shadow: 0 8px 30px rgba(0,0,0,0.15);
                }
                
                .color-bar {
                    position: absolute;
                    top: 0;
                    left: 0;
                    right: 0;
                    height: 35px;
                    background: #88a200;
                    z-index: 10;
                }
                
                .portrait-img {
                    width: 100%;
                    height: 100%;
                    object-fit: cover;
                }
                
                /* Vertical line accent */
                .vertical-line {
                    position: absolute;
                    left: 0;
                    top: 0;
                    bottom: 0;
                    width: 2px;
                    background: #88a200;
                }
                
                /* Text sections */
                .main-text {
                    font-size: 68px;
                    font-weight: 900;
                    color: #88a200;
                    text-align: center;
                    margin-bottom: 40px;
                    letter-spacing: 2px;
                }
                
                .sub-text {
                    font-size: 36px;
                    color: #bf6271;
                    text-align: center;
                    font-weight: 500;
                    letter-spacing: 1px;
                }
                
                .footer-text {
                    position: absolute;
                    bottom: 30px;
                    left: 87px;
                    font-size: 28px;
                    color: #bf6271;
                    font-weight: 500;
                }
            </style>
        </head>
        <body>
            <div class="portrait-container">
                <div class="portrait-frame-back"></div>
                <div class="portrait-frame-front">
                    <div class="color-bar"></div>
                    <img src="{{ portrait_data }}" class="portrait-img" alt="Portrait">
                    <div class="vertical-line"></div>
                </div>
            </div>
            
            <div class="main-text">{{ name }}总讲{{ keyword }}</div>
            <div class="sub-text">一起共同用{{ keyword }}建设高效组织</div>
            
            <div class="footer-text">关注我</div>
        </body>
        </html>
        """
        
        template = Template(html_template)
        return template.render(
            name=name,
            keyword=keyword,
            portrait_data=portrait_base64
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

    async def generate_from_processed_data(self, title, cover_body, body_pages, golden_sentences, bold_phrases, viewpoint_statements):
        """Generate all pages from pre-processed data."""
        print("Generating cover...")
        cover_html = self.generate_cover_html(title, cover_body, self.config.get('character_portrait_path', 'template/people.png'), golden_sentences, bold_phrases, viewpoint_statements)
        await self.capture_screenshot(cover_html, os.path.join(self.output_dir, 'sop_1.png'))
        
        for i, page_text in enumerate(body_pages, start=2):
            print(f"Generating page {i}...")
            body_html = self.generate_body_html(page_text, golden_sentences, bold_phrases, viewpoint_statements)
            await self.capture_screenshot(body_html, os.path.join(self.output_dir, f'sop_{i}.png'))
        
        print("Generating back cover...")
        back_cover_html = self.generate_back_cover_html(self.config['name'], self.config['core_keyword'], self.config.get('character_portrait_path', 'template/people.png'))
        await self.capture_screenshot(back_cover_html, os.path.join(self.output_dir, f'sop_{len(body_pages) + 2}.png'))
        
        print(f"\nImage generation complete! Total pages: {len(body_pages) + 2}")