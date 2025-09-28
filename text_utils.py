
import os
import re
from PIL import ImageFont

# This file contains the original PIL-based text measurement and splitting logic.
# It is kept to ensure that the pagination of text remains identical to the
# previous working version, as requested.

# --- Configuration & Constants ---
# 使用随项目发布的字体（把文件放到 fonts 目录）
FONT_PATH = os.path.join(os.path.dirname(__file__), 'fonts', 'NotoSansSC-Regular.otf')
if not os.path.exists(FONT_PATH):
    raise FileNotFoundError(f'Bundled font not found: {FONT_PATH}')

LINE_SPACING = 16

# --- Text Measurement and Splitting Functions ---

def get_actual_line_height(font):
    """Gets the actual line height including spacing."""
    try:
        bbox = font.getbbox("国")
        char_height = bbox[3] - bbox[1]
        return char_height + LINE_SPACING
    except AttributeError:
        # Fallback for older Pillow versions
        return font.getsize("国")[1] + LINE_SPACING

def wrap_text_char_by_char(text, font, max_width):
    """Wraps text to fit into the max_width, character by character."""
    lines = []
    current_line = ""
    current_width = 0
    letter_spacing = 0.5  # Match the CSS letter-spacing

    tokens = re.split(r'(<.*?>)', text)  # Handle styling tags

    for token in tokens:
        if not token:
            continue
        if token.startswith('<') and token.endswith('>'):
            current_line += token
            continue

        for char in token:
            try:
                char_width = font.getbbox(char)[2]
            except AttributeError:
                char_width = font.getsize(char)[0]
            
            # Add letter spacing to the character width
            total_char_width = char_width + letter_spacing

            if current_width + total_char_width > max_width and current_line:
                lines.append(current_line)
                current_line = char
                current_width = char_width  # The first character on a new line has no preceding spacing
            else:
                current_line += char
                current_width += total_char_width
    
    if current_line:
        lines.append(current_line)

    return lines

def get_text_height(text, font, max_width):
    """Calculates the height of a block of text after wrapping."""
    line_height = get_actual_line_height(font)
    lines = wrap_text_char_by_char(text, font, max_width)
    return len(lines) * line_height

def split_cover_and_body(all_body_paragraphs, font, text_area_dims):
    """Splits paragraphs between the cover and the remaining body based on height."""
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
            
    return "\n".join(cover_text), "\n".join(remaining_text)

def split_into_sentences(text):
    """Splits text into sentences, keeping delimiters."""
    if not text: return []
    parts = re.split(r'([。！？.?!])', text)
    if parts and not parts[-1]: parts.pop()
    sentences = ["".join(parts[i:i+2]) for i in range(0, len(parts), 2)]
    return [s for s in sentences if s]

def split_text_into_pages(text, font, text_area_dims):
    """Splits a long text into multiple pages based on calculated height."""
    if not text: return []
    
    max_width, max_height = text_area_dims
    pages = []
    paragraphs = text.split('\n')
    current_page_paras = []
    current_height = 0
    
    for paragraph in paragraphs:
        if not paragraph.strip(): continue
            
        para_height = get_text_height(paragraph, font, max_width)
        
        if current_height + para_height <= max_height:
            current_page_paras.append(paragraph)
            current_height += para_height
        else:
            # If the current page has content, finalize it.
            if current_page_paras:
                pages.append("\n".join(current_page_paras))
            
            # If the paragraph itself is too long for a page, split it by sentence.
            if para_height > max_height:
                sentences = split_into_sentences(paragraph)
                sentence_page = []
                sentence_height = 0
                for sentence in sentences:
                    sent_height = get_text_height(sentence, font, max_width)
                    if sentence_height + sent_height > max_height:
                        if sentence_page:
                            pages.append("".join(sentence_page))
                        sentence_page = [sentence]
                        sentence_height = sent_height
                    else:
                        sentence_page.append(sentence)
                        sentence_height += sent_height
                if sentence_page:
                    pages.append("".join(sentence_page))
                current_page_paras = []
                current_height = 0
            else:
                # Start a new page with the current paragraph.
                current_page_paras = [paragraph]
                current_height = para_height
    
    # Add the last page if it has content.
    if current_page_paras:
        pages.append("\n".join(current_page_paras))
        
    return pages

def add_line_breaks_for_rules(text):
    """Adds line breaks before specific keywords for better formatting."""
    patterns = [
        (r'(?<=[。！？])\s*(?=首先[，、])', '\n'),
        (r'(?<=[。！？])\s*(?=其次[，、])', '\n'),
        (r'(?<=[。！？])\s*(?=然后[，、])', '\n'),
        (r'(?<=[。！？])\s*(?=最后[，、])', '\n'),
        (r'(?<=[。！？])\s*(?=\d+[\.、])', '\n'),
    ]
    processed_text = text
    for pattern, replacement in patterns:
        processed_text = re.sub(pattern, replacement, processed_text)
    processed_text = re.sub(r'\n\n+', '\n', processed_text)
    return processed_text.strip()
