import os
import json
import shutil
import asyncio
from image_generator import (
    split_text_into_pages,
    split_cover_and_body,
    generate_cover_html,
    generate_body_html,
    generate_back_cover_html,
    render_html_and_screenshot,
    # PIL-related imports for text splitting
    BODY_TEXT_AREA,
    COVER_BODY_TEXT_AREA,
    BODY_FONT_SIZE,
    FONT_PATH
)
from PIL import ImageFont
from llm_handler import get_styled_text_data

def read_content(file_path='content.txt'):
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

def apply_styling_markup(text, golden_sentences, bold_phrases, viewpoint_statements):
    if not text:
        return text
    result = text
    for sentence in viewpoint_statements:
        if sentence and sentence in result:
            if f"<VIEWPOINT>{sentence}</VIEWPOINT>" not in result:
                result = result.replace(sentence, f"<VIEWPOINT>{sentence}</VIEWPOINT>")
    for phrase in bold_phrases:
        if phrase and phrase in result:
            if f"<BOLD>{phrase}</BOLD>" not in result:
                result = result.replace(phrase, f"<BOLD>{phrase}</BOLD>")
    for sentence in golden_sentences:
        if sentence and sentence in result:
            if f"<RED>{sentence}</RED>" not in result:
                result = result.replace(sentence, f"<RED>{sentence}</RED>")
    return result

async def main():
    # 1. Load config and clean output directory
    with open('config.json', 'r', encoding='utf-8') as f:
        config = json.load(f)
    output_dir = 'output'
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)

    avatar_path = config.get('character_portrait_path', 'template/people.png')

    # 2. Read content and get AI styling
    full_content = read_content()
    golden_sentences, bold_phrases, viewpoint_statements = get_styled_text_data(full_content)
    
    lines = [line.strip() for line in full_content.split('\n') if line.strip()]
    if len(lines) < 2:
        print("Error: Content is too short.")
        return
    
    title = lines[0]
    full_body_text = "\n".join(lines[1:])

    # 3. Load font for PIL-based text splitting
    try:
        body_font = ImageFont.truetype(FONT_PATH, BODY_FONT_SIZE)
    except IOError:
        print(f"Font not found: '{FONT_PATH}'. Using default.")
        body_font = ImageFont.load_default()

    # 4. Split text into pages using original PIL-based logic
    cover_dims = (COVER_BODY_TEXT_AREA[2] - COVER_BODY_TEXT_AREA[0], COVER_BODY_TEXT_AREA[3] - COVER_BODY_TEXT_AREA[1])
    raw_cover_body, raw_remaining_body = split_cover_and_body(full_body_text.split('\n'), body_font, cover_dims)
    
    body_dims = (BODY_TEXT_AREA[2] - BODY_TEXT_AREA[0], BODY_TEXT_AREA[3] - BODY_TEXT_AREA[1])
    raw_pages = split_text_into_pages(raw_remaining_body, body_font, body_dims)

    # 5. Apply styling markup
    marked_up_cover_body = apply_styling_markup(raw_cover_body, golden_sentences, bold_phrases, viewpoint_statements)
    marked_up_pages = [apply_styling_markup(page, golden_sentences, bold_phrases, viewpoint_statements) for page in raw_pages]

    # 6. Generate HTML and render pages with Playwright
    print("Generating cover...")
    cover_html = generate_cover_html(marked_up_cover_body, title, avatar_path)
    await render_html_and_screenshot(cover_html, os.path.join(output_dir, 'sop_1.png'))

    page_counter = 2
    for page_text in marked_up_pages:
        print(f"Generating page {page_counter}...")
        body_html = generate_body_html(page_text)
        await render_html_and_screenshot(body_html, os.path.join(output_dir, f'sop_{page_counter}.png'))
        page_counter += 1

    print("Generating back cover...")
    back_cover_html = generate_back_cover_html(config['name'], config['core_keyword'], avatar_path)
    await render_html_and_screenshot(back_cover_html, os.path.join(output_dir, f'sop_{page_counter}.png'))

    print(f"\nImage generation complete! Total pages: {page_counter}")
    print(f"Output directory: {output_dir}")

if __name__ == '__main__':
    # Ensure we run the async main function
    asyncio.run(main())