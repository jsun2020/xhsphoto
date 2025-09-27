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

def wrap_text_char_by_char(text, font, max_width):
    """Wraps text to fit into the max_width, character by character, ignoring styling tags."""
    lines = []
    current_line = ""
    current_width = 0

    # Tokenize by tags to handle them separately from text
    tokens = re.split(r'(<.*?>)', text)

    for token in tokens:
        if not token: continue

        if token.startswith('<') and token.endswith('>'):
            # It's a tag, just append it to the current line
            current_line += token
            continue

        # It's text, process it character by character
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

def draw_styled_and_justified_text(draw, pos, text, font, bold_font, max_width, default_fill="#333333"):
    """
    Draws text with justification and handles styling tags, word wrapping, and typographic rules with a unified spacing model.
    """
    # --- 1. Tokenize Text --- 
    if text.startswith('<VIEWPOINT>'):
        text = text[len('<VIEWPOINT>'):]

    text = text.replace('\n', ' <NEWLINE> ')
    tokens = re.split(r'(SOP|<RED>|</RED>|<BOLD>|</BOLD>|<VIEWPOINT>|</VIEWPOINT>| <NEWLINE> )|', text)
    
    styled_tokens = []
    is_red = False
    is_bold = False

    for token in tokens:
        if not token: continue
        if token == '<RED>': is_red = True; continue
        elif token == '</RED>': is_red = False; continue
        elif token == '<BOLD>': is_bold = True; continue
        elif token == '</BOLD>': is_bold = False; continue
        elif token == '<VIEWPOINT>': styled_tokens.append( ('<VIEWPOINT>', False, False) ); continue
        elif token == '</VIEWPOINT>': continue
        elif token == ' <NEWLINE> ': styled_tokens.append( ('\n', False, False) ); continue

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
        if token == '\n' or token == '<VIEWPOINT>':
            if current_line:
                lines.append(current_line)
            lines.append([(token, False, False)]) # Represent newline/viewpoint as a special line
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
        if line and line[0][0] in ('\n', '<VIEWPOINT>'):
            corrected_lines.append(line)
            continue
        
        if i > 0 and line and line[0][0] in punctuation:
            if corrected_lines:
                for j in range(len(corrected_lines) - 1, -1, -1):
                    if corrected_lines[j] and corrected_lines[j][0][0] not in ('\n', '<VIEWPOINT>'):
                        corrected_lines[j].append(line.pop(0))
                        break
        if line:
            corrected_lines.append(line)

    # --- 4. Drawing Logic --- 
    y = pos[1]
    line_content_height = font.getmetrics()[0] + font.getmetrics()[1]

    for i, line in enumerate(corrected_lines):
        # Handle paragraph breaks
        if line and line[0][0] in ('\n', '<VIEWPOINT>'):
            y += LINE_SPACING # Add only the paragraph spacing
            continue

        x = pos[0]
        line_width = sum((bold_font if bold else font).getbbox(token)[2] for token, bold, red in line)

        space_to_add = 0
        if i < len(corrected_lines) - 1 and len(line) > 1 and line_width > 0.7 * max_width:
            total_space_to_add = max_width - line_width
            if total_space_to_add > 0:
                space_to_add = total_space_to_add / (len(line) - 1)
        
        for token, bold, red in line:
            current_font = bold_font if bold else font
            current_fill = "#FF0000" if red else default_fill
            draw.text((x, y), token, font=current_font, fill=current_fill)
            x += current_font.getbbox(token)[2] + space_to_add
        
        # Advance y by the height of the line content plus the line spacing
        y += line_content_height + LINE_SPACING

def get_paragraph_height(paragraph, font, max_width):
    """Calculates the height of a paragraph after wrapping, consistent with the drawing logic."""
    lines = wrap_text_char_by_char(paragraph, font, max_width)
    if not lines:
        return 0
    line_height = font.getmetrics()[0] + font.getmetrics()[1] + LINE_SPACING
    return len(lines) * line_height

def get_sentence_height(sentence, font, max_width):
    """Calculates the height of a sentence after wrapping, consistent with the drawing logic."""
    lines = wrap_text_char_by_char(sentence, font, max_width)
    if not lines:
        return 0
    line_height = font.getmetrics()[0] + font.getmetrics()[1] + LINE_SPACING
    return len(lines) * line_height

def split_cover_and_body(all_body_paragraphs, font, text_area_dims):
    max_width, max_height = text_area_dims
    cover_paragraphs = []
    remaining_paragraphs = []
    current_height = 0

    for i, paragraph in enumerate(all_body_paragraphs):
        paragraph_height = get_paragraph_height(paragraph, font, max_width)
        if current_height + paragraph_height <= max_height:
            cover_paragraphs.append(paragraph)
            current_height += paragraph_height
        else:
            remaining_paragraphs = all_body_paragraphs[i:]
            break
    else:
        remaining_paragraphs = []

    if cover_paragraphs:
        return "\n".join(cover_paragraphs), "\n".join(remaining_paragraphs)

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
            remaining_text = "".join(sentences[i:])
            return "".join(cover_sentences), remaining_text
            
    return "".join(cover_sentences), ""

def split_into_sentences(text):
    """Splits text into sentences, keeping the delimiters and ensuring no text is lost."""
    if not text:
        return []
    parts = re.split(r'([。！？.?!])', text)
    
    if parts[-1] == '':
        parts.pop()
        
    sentences = []
    for i in range(0, len(parts), 2):
        sentence = parts[i]
        if i + 1 < len(parts):
            sentence += parts[i+1]
        if sentence:
            sentences.append(sentence)
            
    return sentences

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