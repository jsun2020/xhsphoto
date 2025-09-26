from PIL import Image, ImageDraw, ImageFont
import os
import re

# --- Configuration & Constants ---
# NOTE: These coordinates are ESTIMATES. They may need fine-tuning.
COVER_AVATAR_BOX = (60, 60, 310, 310)  # Estimated box for the avatar on the cover
COVER_TEXT_AREA = (60, 515, 760, 705) # Estimated box for the title text
BODY_TEXT_AREA = (80, 80, 784, 1104)   # Estimated box for the body text
BACK_COVER_TEXT_AREA = (80, 800, 800, 900) # Estimated box for the back cover text

# NOTE: A valid Chinese font path is required.
# For Windows:
FONT_PATH = 'C:/Windows/Fonts/msyh.ttc'
# For MacOS:
# FONT_PATH = '/System/Library/Fonts/PingFang.ttc'
if not os.path.exists(FONT_PATH):
    # Fallback for other systems, may not support Chinese characters.
    FONT_PATH = 'arial.ttf'

TITLE_FONT_SIZE = 68
BODY_FONT_SIZE = 32
LINE_SPACING = 28

def draw_justified_text(draw, pos, text, font, fill, max_width):
    """Draws justified text, respecting explicit newline characters for paragraphs."""
    y = pos[1]
    paragraphs = text.split('\n')

    for paragraph in paragraphs:
        paragraph = paragraph.strip()
        if not paragraph:
            continue

        lines = wrap_text_char_by_char(paragraph, font, max_width)

        if not lines:
            continue

        for i, line in enumerate(lines):
            x = pos[0]
            
            if i < len(lines) - 1 and len(line) > 1:
                line_width = font.getbbox(line)[2]
                total_space_to_add = max_width - line_width
                space_to_add = total_space_to_add / (len(line) - 1)

                for char in line:
                    draw.text((x, y), char, font=font, fill=fill)
                    x += font.getbbox(char)[2] + space_to_add
            else:
                draw.text((x, y), line, font=font, fill=fill)

            # Use the ORIGINAL line spacing logic as requested by the user
            y += font.getbbox(line)[3] + LINE_SPACING

def add_line_breaks_for_rules(text):
    """Adds newline characters before specific keywords and list items for formatting."""
    import re
    # This pattern now also matches surrounding whitespace (\s*) to prevent double newlines.
    pattern = re.compile(r'\s*((?:首先|其次|然后|最后)，|\d+\.\s?|[一二三四五六七八九十]+、)\s*')
    # The replacement ensures a single newline before the item and a single space after.
    processed_text = pattern.sub(r'\n\1 ', text)
    return processed_text.lstrip()

def wrap_text_char_by_char(text, font, max_width):
    """Wraps text to fit into the max_width, character by character."""
    lines = []
    line = ""
    for char in text:
        if font.getbbox(line + char)[2] <= max_width:
            line += char
        else:
            lines.append(line)
            line = char
    lines.append(line)
    return lines

def get_paragraph_height(paragraph, font, max_width):
    """Calculates the height of a paragraph after wrapping."""
    lines = wrap_text_char_by_char(paragraph, font, max_width)
    if not lines:
        return 0
    
    line_heights = [font.getbbox(line)[3] - font.getbbox(line)[1] for line in lines]
    total_text_height = sum(line_heights)
    total_spacing = (len(lines) - 1) * LINE_SPACING
    
    return total_text_height + total_spacing

def split_cover_and_body(all_body_paragraphs, font, text_area_dims):
    max_width, max_height = text_area_dims
    cover_paragraphs = []
    remaining_paragraphs = []
    current_height = 0

    # Try to fit whole paragraphs first
    for i, paragraph in enumerate(all_body_paragraphs):
        paragraph_height = get_paragraph_height(paragraph, font, max_width)
        if current_height + paragraph_height <= max_height:
            cover_paragraphs.append(paragraph)
            current_height += paragraph_height
        else:
            remaining_paragraphs = all_body_paragraphs[i:]
            break
    else: # This 'else' belongs to the 'for' loop, it executes if the loop completes without break
        remaining_paragraphs = []

    # If whole paragraphs were found, return them
    if cover_paragraphs:
        return "\n".join(cover_paragraphs), "\n".join(remaining_paragraphs)

    # --- Fallback logic ---
    # If no whole paragraphs fit, fill the cover with sentences from the beginning of the text.
    
    full_text = "\n".join(all_body_paragraphs)
    sentences = split_into_sentences(full_text)
    
    cover_sentences = []
    current_height = 0
    
    for i, sentence in enumerate(sentences):
        sentence_height = get_sentence_height(sentence, font, max_width)
        if current_height + sentence_height <= max_height:
            cover_sentences.append(sentence)
            current_height += sentence_height
        else:
            # The rest of the sentences form the remaining text
            remaining_text = "".join(sentences[i:])
            return "".join(cover_sentences), remaining_text
            
    # If all sentences fit on the cover
    return "".join(cover_sentences), ""


def split_into_sentences(text):
    """Splits text into sentences, keeping the delimiters."""
    sentences = re.split(r'([。！？.?!])', text)
    if len(sentences) > 1:
        # Join sentence parts with their corresponding punctuation
        return [sentences[i] + sentences[i+1] for i in range(0, len(sentences) - 1, 2)]
    return sentences

def get_sentence_height(sentence, font, max_width):
    """Calculates the height of a sentence after wrapping."""
    lines = wrap_text_char_by_char(sentence, font, max_width)
    if not lines:
        return 0

    line_heights = [font.getbbox(line)[3] - font.getbbox(line)[1] for line in lines]
    total_text_height = sum(line_heights)
    total_spacing = (len(lines) - 1) * LINE_SPACING
    
    return total_text_height + total_spacing

def split_text_into_pages(text, font, text_area_dims):
    """Splits text into pages, respecting sentence boundaries."""
    max_width, max_height = text_area_dims
    pages = []
    
    if not text:
        return pages

    sentences = split_into_sentences(text)
    
    current_page_sentences = []
    current_height = 0

    for sentence in sentences:
        sentence_height = get_sentence_height(sentence, font, max_width)
        
        if current_height + sentence_height <= max_height:
            current_page_sentences.append(sentence)
            current_height += sentence_height
        else:
            pages.append("".join(current_page_sentences))
            current_page_sentences = [sentence]
            current_height = sentence_height
            
    if current_page_sentences:
        pages.append("".join(current_page_sentences))
        
    return pages

# --- New, more detailed constants for the cover ---
COVER_AVATAR_BOX = (75, 205, 320, 450)
COVER_TITLE_AREA = (60, 515, 756, 705) # Re-estimated for title position 2
COVER_BODY_TEXT_AREA = (60, 780, 810, 1104) # New area for initial body text position 3


def create_cover(title, cover_body_text, template_path, avatar_path, output_path):
    """Generates the cover image with corrected layout (avatar, title, initial body text)."""
    base = Image.open(template_path).convert('RGBA')
    avatar = Image.open(avatar_path).convert('RGBA')
    draw = ImageDraw.Draw(base)

    # 1. Handle Avatar (Square)
    avatar = avatar.resize((COVER_AVATAR_BOX[2] - COVER_AVATAR_BOX[0], COVER_AVATAR_BOX[3] - COVER_AVATAR_BOX[1]), Image.LANCZOS)
    base.paste(avatar, COVER_AVATAR_BOX, avatar) # Paste the square avatar directly

    # 2. Draw Main Title (with wrapping, justification, and uppercase)
    title = title.upper()
    title_font = ImageFont.truetype(FONT_PATH, TITLE_FONT_SIZE)
    draw_justified_text(draw, (COVER_TITLE_AREA[0], COVER_TITLE_AREA[1]), title, title_font, "#000000", COVER_TITLE_AREA[2] - COVER_TITLE_AREA[0])

    # 3. Draw Initial Body Text (with wrapping)
    body_font = ImageFont.truetype(FONT_PATH, BODY_FONT_SIZE)
    wrapped_cover_body = "\n".join(wrap_text_char_by_char(cover_body_text, body_font, COVER_BODY_TEXT_AREA[2] - COVER_BODY_TEXT_AREA[0]))
    draw.text((COVER_BODY_TEXT_AREA[0], COVER_BODY_TEXT_AREA[1]), wrapped_cover_body, font=body_font, fill="#333333", spacing=LINE_SPACING)

    base.save(output_path)
    print(f"Generated corrected cover: {output_path}")

def create_body_page(text, template_path, output_path):
    """Generates a content page with justified text and rule-based line breaks."""
    base = Image.open(template_path).convert('RGBA')
    draw = ImageDraw.Draw(base)
    font = ImageFont.truetype(FONT_PATH, BODY_FONT_SIZE)

    max_width = BODY_TEXT_AREA[2] - BODY_TEXT_AREA[0]
    
    # Apply formatting rules to insert line breaks before drawing
    formatted_text = add_line_breaks_for_rules(text)

    draw_justified_text(
        draw,
        (BODY_TEXT_AREA[0], BODY_TEXT_AREA[1]),
        formatted_text,
        font,
        "#333333",
        max_width
    )

    base.save(output_path)
    print(f"Generated: {output_path}")

def create_back_cover(name, core_keyword, character_portrait_path, template_path, output_path):
    """Generates the back cover with a masked, overlapping portrait effect."""
    base = Image.open(template_path).convert('RGBA')
    portrait = Image.open(character_portrait_path).convert('RGBA')
    draw = ImageDraw.Draw(base)

    # Create a transparent canvas to perform the image composition.
    canvas = Image.new('RGBA', base.size, (0, 0, 0, 0))

    # Define coordinates for the two overlapping images.
    coords1 = (39, 225, 677, 734)  # Bottom layer
    coords2 = (92, 296, 723, 807)  # Top layer

    size1 = (coords1[2] - coords1[0], coords1[3] - coords1[1])
    size2 = (coords2[2] - coords2[0], coords2[3] - coords2[1])

    portrait1 = portrait.resize(size1, Image.LANCZOS)
    portrait2 = portrait.resize(size2, Image.LANCZOS)

    # 1. Paste the bottom layer onto the canvas.
    canvas.paste(portrait1, coords1, portrait1)

    # 2. Create a "hole" in the bottom layer where the top layer will be.
    # This is done by pasting a transparent box using the top layer's alpha as a mask.
    hole_mask = portrait2.getchannel('A')
    transparent_filler = Image.new('RGBA', size2, (0, 0, 0, 0))
    canvas.paste(transparent_filler, coords2, mask=hole_mask)

    # 3. Paste the top layer into the hole.
    canvas.paste(portrait2, coords2, portrait2)

    # 4. Paste the final composited canvas onto the base template.
    # This preserves the original frames from the template.
    base.paste(canvas, (0, 0), canvas)

    # --- Text ---
    font = ImageFont.truetype(FONT_PATH, BODY_FONT_SIZE)
    
    # Text 1: "{Name}总讲{Core Keyword}"
    text1 = f"{name}总讲{core_keyword}"
    color1 = (136, 162, 0)
    text1_bbox = draw.textbbox((0, 0), text1, font=font)
    text1_width = text1_bbox[2] - text1_bbox[0]
    text1_pos_x = (base.width - text1_width) / 2
    text1_pos_y = 900 # Estimated Y position
    draw.text((text1_pos_x, text1_pos_y), text1, font=font, fill=color1)

    # Text 2: "一起共同用{Core Keyword}建设高效组织"
    text2 = f"一起共同用{core_keyword}建设高效组织"
    color2 = (191, 98, 113)
    text2_bbox = draw.textbbox((0, 0), text2, font=font)
    text2_width = text2_bbox[2] - text2_bbox[0]
    text2_pos_x = (base.width - text2_width) / 2
    # Using the previously determined Y position for the second text line.
    text2_pos_y = text1_pos_y + (text1_bbox[3] - text1_bbox[1]) + 80 
    draw.text((text2_pos_x, text2_pos_y), text2, font=font, fill=color2)

    base.save(output_path)
    print(f"Generated back cover: {output_path}")