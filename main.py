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

def read_content(file_path='content.txt'):
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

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

    # --- Read and Split Content ---
    full_content = read_content()
    lines = [line.strip() for line in full_content.split('\n') if line.strip()]
    
    title = lines[0]
    final_paragraph = lines[-1]
    all_body_paragraphs = lines[1:-1] # All paragraphs between title and final_paragraph

    # --- Determine cover_body_text and remaining_body_text ---
    try:
        body_font = ImageFont.truetype(FONT_PATH, BODY_FONT_SIZE)
    except IOError:
        print(f"Font file not found at '{FONT_PATH}'. Using default font.")
        body_font = ImageFont.load_default()

    cover_body_text_area_dims = (COVER_BODY_TEXT_AREA[2] - COVER_BODY_TEXT_AREA[0], COVER_BODY_TEXT_AREA[3] - COVER_BODY_TEXT_AREA[1])
    
    cover_body_text, remaining_body_text_for_pages = split_cover_and_body(
        all_body_paragraphs,
        body_font,
        cover_body_text_area_dims
    )

    # --- Generate Cover Page ---
    create_cover(
        title=title,
        cover_body_text=cover_body_text,
        template_path=cover_template_path,
        avatar_path=avatar_path,
        output_path=os.path.join(output_dir, 'sop_1.png')
    )

    # --- Generate Body Pages ---
    body_text_area_dims = (BODY_TEXT_AREA[2] - BODY_TEXT_AREA[0], BODY_TEXT_AREA[3] - BODY_TEXT_AREA[1])
    pages = split_text_into_pages(remaining_body_text_for_pages, body_font, body_text_area_dims)

    for i, page_text in enumerate(pages):
        create_body_page(
            text=page_text,
            template_path=body_template_path,
            output_path=os.path.join(output_dir, f'sop_{i+2}.png')
        )

    # --- Generate Back Cover Page ---
    create_back_cover(
        name=config['name'],
        core_keyword=config['core_keyword'],
        background_image_path=os.path.join(output_dir, 'sop_1.png'), # Use cover as background
        person_image_path=config['character_portrait_path'], # Use configured portrait for person
        template_path=back_cover_template_path,
        output_path=os.path.join(output_dir, f'sop_{len(pages) + 2}.png')
    )

    print("\nImage generation process completed successfully.")

if __name__ == '__main__':
    main()
