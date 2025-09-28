
import asyncio
import json
import shutil
import os
from PIL import ImageFont

# Import the new generator and the preserved text processing functions
from image_generator import XHSTemplateGenerator
from text_utils import (
    split_cover_and_body,
    split_text_into_pages,
    add_line_breaks_for_rules,
    get_actual_line_height, 
    FONT_PATH
)
from llm_handler import get_styled_text_data, get_name_and_keyword

# Constants for text splitting, now imported from text_utils or defined here
BODY_FONT_SIZE = 32
# These values correspond to the original PIL template areas
COVER_BODY_TEXT_AREA = (60, 780, 810, 1072)
BODY_TEXT_AREA = (80, 80, 784, 1072)

def read_content(file_path='content.txt'):
    """Reads text content from a file."""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

def apply_styling_markup(text, golden_sentences, bold_phrases, viewpoint_statements):
    """Applies styling tags to the text. This logic is preserved."""
    if not text:
        return text
    result = text
    # Apply viewpoint tags
    for sentence in viewpoint_statements:
        if sentence and sentence in result:
            result = result.replace(sentence, f"<VIEWPOINT>{sentence}</VIEWPOINT>")
    # Apply bold tags
    for phrase in bold_phrases:
        if phrase and phrase in result:
            result = result.replace(phrase, f"<BOLD>{phrase}</BOLD>")
    # Apply red tags
    for sentence in golden_sentences:
        if sentence and sentence in result:
            # Clean newlines within the sentence before wrapping
            clean_sentence = sentence.replace('\n', ' ')
            result = result.replace(sentence, f"<RED>{clean_sentence}</RED>")
    return result

async def main():
    """Main orchestration function, adapted from the user's example."""
    # Clean output directory
    if os.path.exists('output'):
        shutil.rmtree('output')
    os.makedirs('output')

    # --- Start of preserved logic ---
    
    # Read content and get AI styling
    full_content = read_content()
    name, core_keyword = get_name_and_keyword(full_content)
    golden_sentences, bold_phrases, viewpoint_statements = get_styled_text_data(full_content)
    
    # Split content into title and body
    lines = [line.strip() for line in full_content.split('\n') if line.strip()]
    title = lines[0]
    all_body_paragraphs = lines[1:]
    
    # Load font for measurement (still needed for text splitting)
    try:
        body_font = ImageFont.truetype(FONT_PATH, BODY_FONT_SIZE)
    except IOError:
        print(f"Warning: Font '{FONT_PATH}' not found. Using default font for text measurement.")
        body_font = ImageFont.load_default()
    
    css_line_height = get_actual_line_height(body_font)

    # Format and split text using the original PIL-based functions
    full_body_text = "\n".join(all_body_paragraphs)
    formatted_text = add_line_breaks_for_rules(full_body_text)
    
    # Calculate dimensions for splitting
    cover_dims = (COVER_BODY_TEXT_AREA[2] - COVER_BODY_TEXT_AREA[0], COVER_BODY_TEXT_AREA[3] - COVER_BODY_TEXT_AREA[1])
    body_dims = (BODY_TEXT_AREA[2] - BODY_TEXT_AREA[0], BODY_TEXT_AREA[3] - BODY_TEXT_AREA[1])

    # Split cover and body pages
    raw_cover_body, raw_remaining_body = split_cover_and_body(formatted_text.split('\n'), body_font, cover_dims)
    raw_pages = split_text_into_pages(raw_remaining_body, body_font, body_dims)
    
    # Apply styling markup using the original logic
    marked_up_cover_body = apply_styling_markup(raw_cover_body, golden_sentences, bold_phrases, viewpoint_statements)
    marked_up_pages = [apply_styling_markup(page, golden_sentences, bold_phrases, viewpoint_statements) for page in raw_pages]

    # --- End of preserved logic ---

    # --- New rendering step using the XHSTemplateGenerator ---
    print("Initializing HTML generator...")
    generator = XHSTemplateGenerator()
    
    # Pass the pre-stylized text to the generator
    await generator.generate_from_processed_data(
        title,
        marked_up_cover_body,
        marked_up_pages,
        line_height=css_line_height,
        font_path=FONT_PATH,
        name=name,
        core_keyword=core_keyword
    )

if __name__ == '__main__':
    asyncio.run(main())
