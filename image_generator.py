from PIL import Image, ImageDraw, ImageFont
import os
import re

# --- Configuration & Constants ---
COVER_AVATAR_BOX = (75, 205, 320, 450)
COVER_TITLE_AREA = (60, 515, 756, 705)
COVER_BODY_TEXT_AREA = (60, 780, 810, 1104)
BODY_TEXT_AREA = (80, 80, 784, 1104)

# --- Font Configuration ---
FONT_PATH = 'C:/Windows/Fonts/msyh.ttc'
BOLD_FONT_PATH = 'C:/Windows/Fonts/msyhbd.ttc'
if not os.path.exists(FONT_PATH):
    FONT_PATH = 'arial.ttf'
if not os.path.exists(BOLD_FONT_PATH):
    BOLD_FONT_PATH = FONT_PATH

TITLE_FONT_SIZE = 68
BODY_FONT_SIZE = 32
LINE_SPACING = 16

def draw_styled_and_justified_text(draw, pos, text, font, bold_font, max_width, default_fill="#333333"):
    """
    Draws text with justification and handles styling tags, word wrapping, and typographic rules.
    """
    # --- 1. Tokenize Text --- 
    # Handle initial viewpoint tag
    if text.startswith('<VIEWPOINT>'):
        text = text[len('<VIEWPOINT>'):]

    tokens = re.split(r'(SOP|<RED>|</RED>|<BOLD>|</BOLD>|<VIEWPOINT>|</VIEWPOINT>)', text)
    
    styled_tokens = []
    is_red = False
    is_bold = False

    for token in tokens:
        if not token: continue
        if token == '<RED>': is_red = True; continue
        elif token == '</RED>': is_red = False; continue
        elif token == '<BOLD>': is_bold = True; continue
        elif token == '</BOLD>': is_bold = False; continue
        elif token == '<VIEWPOINT>': styled_tokens.append( ('\n', False, False) ); continue
        elif token == '</VIEWPOINT>': continue

        if token == 'SOP':
            styled_tokens.append( (token, is_bold, is_red) )
        else:
            for char in token:
                styled_tokens.append( (char, is_bold, is_red) )

    # --- 2. Line Wrapping --- 
    lines = []
    current_line = []
    current_width = 0
    for token, bold, red in styled_tokens:
        if token == '\n':
            if current_line:
                lines.append(current_line)
            lines.append([('\n', False, False)]) # Represent newline as a special line
            current_line = []
            current_width = 0
            continue

        current_font = bold_font if bold else font
        token_width = current_font.getbbox(token)[2]

        if current_width + token_width > max_width and current_line:
            lines.append(current_line)
            current_line = [(token, bold, red)]
            current_width = token_width
        else:
            current_line.append((token, bold, red))
            current_width += token_width
    if current_line:
        lines.append(current_line)

    # --- 3. Typographic Corrections --- 
    punctuation = ('.', ',', '。', '，', '!', '?', '！', '？')
    corrected_lines = []
    for i, line in enumerate(lines):
        if line and line[0][0] == '\n':
            corrected_lines.append(line)
            continue
        
        if i > 0 and line and line[0][0] in punctuation:
            if corrected_lines:
                # Find the last non-newline line to append to
                for j in range(len(corrected_lines) - 1, -1, -1):
                    if corrected_lines[j] and corrected_lines[j][0][0] != '\n':
                        corrected_lines[j].append(line.pop(0))
                        break
        if line: # If line is not empty after moving punctuation
            corrected_lines.append(line)

    # --- 4. Drawing Logic --- 
    y = pos[1]
    for i, line in enumerate(corrected_lines):
        if line and line[0][0] == '\n':
            y += LINE_SPACING # Correct paragraph spacing
            continue

        x = pos[0]
        line_text = "".join([token for token, _, _ in line])
        line_width = sum((bold_font if bold else font).getbbox(token)[2] for token, bold, red in line)

        space_to_add = 0
        # Justify only if it's not the last line and the line is reasonably full
        if i < len(corrected_lines) - 1 and len(line) > 1 and line_width > 0.7 * max_width:
            total_space_to_add = max_width - line_width
            if total_space_to_add > 0:
                space_to_add = total_space_to_add / (len(line) - 1)
        
        for token, bold, red in line:
            current_font = bold_font if bold else font
            current_fill = "#FF0000" if red else default_fill
            draw.text((x, y), token, font=current_font, fill=current_fill)
            x += current_font.getbbox(token)[2] + space_to_add
        
        y += font.getmetrics()[0] + font.getmetrics()[1] + LINE_SPACING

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
    """Splits text into sentences, keeping the delimiters and ensuring no text is lost."""
    if not text:
        return []
    # Split by sentence-ending punctuation, keeping the delimiter
    parts = re.split(r'([。！？.?!])', text)
    
    # If the text ends with a delimiter, the last element will be an empty string
    if parts[-1] == '':
        parts.pop()
        
    # Re-join the text parts with their delimiters
    sentences = []
    for i in range(0, len(parts), 2):
        sentence = parts[i]
        if i + 1 < len(parts):
            sentence += parts[i+1]
        if sentence:
            sentences.append(sentence)
            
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

def create_cover(title, cover_body_text, template_path, avatar_path, output_path):
    base = Image.open(template_path).convert('RGBA')
    avatar = Image.open(avatar_path).convert('RGBA')
    draw = ImageDraw.Draw(base)

    avatar = avatar.resize((COVER_AVATAR_BOX[2] - COVER_AVATAR_BOX[0], COVER_AVATAR_BOX[3] - COVER_AVATAR_BOX[1]), Image.LANCZOS)
    base.paste(avatar, COVER_AVATAR_BOX, avatar)

    title_font = ImageFont.truetype(FONT_PATH, TITLE_FONT_SIZE)
    draw_styled_and_justified_text(draw, (COVER_TITLE_AREA[0], COVER_TITLE_AREA[1]), title.upper(), title_font, title_font, COVER_TITLE_AREA[2] - COVER_TITLE_AREA[0], default_fill="#000000")

    body_font = ImageFont.truetype(FONT_PATH, BODY_FONT_SIZE)
    bold_body_font = ImageFont.truetype(BOLD_FONT_PATH, BODY_FONT_SIZE)
    draw_styled_and_justified_text(draw, (COVER_BODY_TEXT_AREA[0], COVER_BODY_TEXT_AREA[1]), cover_body_text, body_font, bold_body_font, COVER_BODY_TEXT_AREA[2] - COVER_BODY_TEXT_AREA[0])

    base.save(output_path)
    print(f"Generated cover: {output_path}")

def add_line_breaks_for_rules(text):
    """Adds newline characters before specific keywords and list items for formatting."""
    import re
    # This pattern now uses a negative lookbehind `(?<!\S)` to ensure the marker is at the beginning of a line (not preceded by any non-whitespace character).
    pattern = re.compile(r'(?<!\S)((?:首先|其次|然后|最后)，?|\d+\.\s?|[一二三四五六七八九十]+、)\s*')
    processed_text = pattern.sub(r'\n\1 ', text)
    return processed_text.lstrip()

def create_body_page(text, template_path, output_path):
    base = Image.open(template_path).convert('RGBA')
    draw = ImageDraw.Draw(base)
    body_font = ImageFont.truetype(FONT_PATH, BODY_FONT_SIZE)
    bold_body_font = ImageFont.truetype(BOLD_FONT_PATH, BODY_FONT_SIZE)

    max_width = BODY_TEXT_AREA[2] - BODY_TEXT_AREA[0]
    formatted_text = add_line_breaks_for_rules(text)
    draw_styled_and_justified_text(draw, (BODY_TEXT_AREA[0], BODY_TEXT_AREA[1]), formatted_text, body_font, bold_body_font, max_width)

    base.save(output_path)
    print(f"Generated: {output_path}")

def create_back_cover(name, core_keyword, character_portrait_path, template_path, output_path):
    base = Image.open(template_path).convert('RGBA')
    portrait_img = Image.open(character_portrait_path).convert('RGBA')
    draw = ImageDraw.Draw(base)
    
    body_font = ImageFont.truetype(FONT_PATH, BODY_FONT_SIZE)
    title_font = ImageFont.truetype(FONT_PATH, TITLE_FONT_SIZE)

    coords1 = (39, 225, 677, 734)
    coords2 = (86, 291, 726, 807)
    color_bar_coords = (86, 256, 726, 291)

    size1 = (coords1[2] - coords1[0], coords1[3] - coords1[1])
    portrait1 = portrait_img.resize(size1, Image.LANCZOS)

    size2 = (coords2[2] - coords2[0], coords2[3] - coords2[1])
    portrait2 = portrait_img.resize(size2, Image.LANCZOS)

    base.paste(portrait1, (coords1[0], coords1[1]), portrait1)
    
    draw.rectangle(color_bar_coords, fill=(136, 162, 0))

    base.paste(portrait2, (coords2[0], coords2[1]), portrait2)

    draw.line([(86, 256), (86, 807)], fill=(136, 162, 0), width=2)

    text1_box = (87, 885, 677, 1000)
    text1 = f"{name}总讲{core_keyword}"
    color1 = (136, 162, 0)
    draw_text_in_box(draw, text1_box, text1, title_font, color1)

    text2 = f"一起共同用{core_keyword}建设高效组织"
    color2 = (191, 98, 113)
    draw.text((87, 1096), text2, font=body_font, fill=color2)

    base.save(output_path)
    print(f"Generated back cover: {output_path}")

def draw_text_in_box(draw, box, text, font, fill):
    text_bbox = font.getbbox(text)
    text_width = text_bbox[2] - text_bbox[0]
    text_height = text_bbox[3] - text_bbox[1]
    
    box_width = box[2] - box[0]
    box_height = box[3] - box[1]
    
    x = box[0] + (box_width - text_width) / 2
    y = box[1] + (box_height - text_height) / 2 - text_bbox[1]
    
    draw.text((x, y), text, font=font, fill=fill)