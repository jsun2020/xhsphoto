import os
import json
from image_generator import (
    create_cover,
    create_body_page,
    create_back_cover,
    split_text_into_pages,
    split_cover_and_body,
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
    """Applies <RED>, <BOLD>, and <VIEWPOINT> tags to the text for styling."""
    # Apply viewpoint tags first
    for sentence in viewpoint_statements:
        if sentence in text:
            text = text.replace(sentence, f"<VIEWPOINT>{sentence}</VIEWPOINT>")

    # Apply bold tags
    for phrase in bold_phrases:
        if phrase in text:
            text = text.replace(phrase, f"<BOLD>{phrase}</BOLD>")

    # Apply red tags to golden sentences
    for sentence in golden_sentences:
        if sentence in text:
            text = text.replace(sentence, f"<RED>{sentence}</RED>")
    
    return text

def main():
    # Load config
    with open('config.json', 'r', encoding='utf-8') as f:
        config = json.load(f)

    output_dir = 'output'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    else:
        for file in os.listdir(output_dir):
            os.remove(os.path.join(output_dir, file))

    # --- Define Paths ---
    cover_template_path = 'template/Cover_template.png'
    body_template_path = 'template/body_template.png'
    back_cover_template_path = 'template/Back_cover_template.png'
    avatar_path = 'template/people.png'

    # --- Read and Process Content ---
    full_content = read_content()
    
    # 1. Get styling data from LLM
    golden_sentences, bold_phrases, viewpoint_statements = get_styled_text_data(full_content)

    # 2. Split content into raw text sections
    lines = [line.strip() for line in full_content.split('\n') if line.strip()]
    title = lines[0]
    all_body_paragraphs = lines[1:-1]

    # 3. Perform layout calculations on raw text
    try:
        body_font = ImageFont.truetype(FONT_PATH, BODY_FONT_SIZE)
    except IOError:
        print(f"Font file not found at '{FONT_PATH}'. Using default font.")
        body_font = ImageFont.load_default()

    cover_body_text_area_dims = (COVER_BODY_TEXT_AREA[2] - COVER_BODY_TEXT_AREA[0], COVER_BODY_TEXT_AREA[3] - COVER_BODY_TEXT_AREA[1])
    raw_cover_body, raw_remaining_body = split_cover_and_body(
        all_body_paragraphs,
        body_font,
        cover_body_text_area_dims
    )

    body_text_area_dims = (BODY_TEXT_AREA[2] - BODY_TEXT_AREA[0], BODY_TEXT_AREA[3] - BODY_TEXT_AREA[1])
    raw_pages = split_text_into_pages(raw_remaining_body, body_font, body_text_area_dims)

    # 4. Apply styling markup to the text sections
    marked_up_cover_body = apply_styling_markup(raw_cover_body, golden_sentences, bold_phrases, viewpoint_statements)
    marked_up_pages = [apply_styling_markup(page, golden_sentences, bold_phrases, viewpoint_statements) for page in raw_pages]

    # --- 5. Generate Pages with Marked-up Text ---
    create_cover(
        title=title,
        cover_body_text=marked_up_cover_body,
        template_path=cover_template_path,
        avatar_path=avatar_path,
        output_path=os.path.join(output_dir, 'sop_1.png')
    )

    for i, page_text in enumerate(marked_up_pages):
        create_body_page(
            text=page_text,
            template_path=body_template_path,
            output_path=os.path.join(output_dir, f'sop_{i+2}.png')
        )

    # --- Generate Back Cover Page ---
    create_back_cover(
        name=config['name'],
        core_keyword=config['core_keyword'],
        character_portrait_path=config['character_portrait_path'],
        template_path=back_cover_template_path,
        output_path=os.path.join(output_dir, f'sop_{len(raw_pages) + 2}.png')
    )

    print("\nImage generation process completed successfully.")

if __name__ == '__main__':
    main()
