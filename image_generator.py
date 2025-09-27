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

def get_actual_line_height(font):
    """获取实际的行高（包括行间距）"""
    # 使用一个标准字符来获取实际高度
    bbox = font.getbbox("国")
    char_height = bbox[3] - bbox[1]
    return char_height + LINE_SPACING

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
    Draws text with justification and handles styling tags, word wrapping, and typographic rules.
    """
    # 获取实际行高
    line_height = get_actual_line_height(font)
    
    # --- 1. Tokenize Text --- 
    if text.startswith('<VIEWPOINT>'):
        text = text[len('<VIEWPOINT>'):]

    # 保留原始换行符
    tokens = re.split(r'(SOP|<RED>|</RED>|<BOLD>|</BOLD>|<VIEWPOINT>|</VIEWPOINT>|\n)', text)
    
    styled_tokens = []
    is_red = False
    is_bold = False

    for token in tokens:
        if not token: continue
        if token == '<RED>': is_red = True; continue
        elif token == '</RED>': is_red = False; continue
        elif token == '<BOLD>': is_bold = True; continue
        elif token == '</BOLD>': is_bold = False; continue
        elif token == '<VIEWPOINT>': styled_tokens.append(('<VIEWPOINT>', False, False)); continue
        elif token == '</VIEWPOINT>': continue
        elif token == '\n': styled_tokens.append(('\n', False, False)); continue

        if token == 'SOP':
            styled_tokens.append((token, is_bold, is_red))
        else:
            for char in token:
                styled_tokens.append((char, is_bold, is_red))

    # --- 2. Line Wrapping --- 
    lines = []
    current_line = []
    current_width = 0

    for token, bold, red in styled_tokens:
        if token == '\n' or token == '<VIEWPOINT>':
            if current_line:
                lines.append(current_line)
            lines.append([(token, False, False)])  # 特殊标记行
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

    # --- 3. Typographic Corrections (保持不变) --- 
    punctuation = ('.', ',', '。', '，', '!', '?', '！', '？', ':', '：')
    corrected_lines = []
    for i, line in enumerate(lines):
        if line and line[0][0] in ('\n', '<VIEWPOINT>'):
            corrected_lines.append(line)
            continue
        
        # 标点符号不能出现在行首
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

    for i, line in enumerate(corrected_lines):
        # 处理段落换行
        if line and line[0][0] in ('\n', '<VIEWPOINT>'):
            y += LINE_SPACING  # 只添加段落间距
            continue

        x = pos[0]
        line_width = sum((bold_font if bold else font).getbbox(token)[2] for token, bold, red in line)

        # 计算字符间距（用于两端对齐）
        space_to_add = 0
        if i < len(corrected_lines) - 1 and len(line) > 1 and line_width > 0.7 * max_width:
            next_line = corrected_lines[i + 1] if i + 1 < len(corrected_lines) else None
            # 不对段落最后一行进行两端对齐
            if next_line and next_line[0][0] not in ('\n', '<VIEWPOINT>'):
                total_space_to_add = max_width - line_width
                if total_space_to_add > 0:
                    space_to_add = total_space_to_add / (len(line) - 1)
        
        # 绘制每个字符
        for token, bold, red in line:
            current_font = bold_font if bold else font
            current_fill = "#FF0000" if red else default_fill
            draw.text((x, y), token, font=current_font, fill=current_fill)
            x += current_font.getbbox(token)[2] + space_to_add
        
        # 移动到下一行
        y += line_height
def get_text_height(text, font, max_width):
    """计算文本渲染后的实际高度"""
    line_height = get_actual_line_height(font)
    
    # 简化的行数计算
    lines = []
    current_width = 0
    line_count = 1
    
    # 分割文本并计算行数
    paragraphs = text.split('\n')
    
    for para_idx, paragraph in enumerate(paragraphs):
        if para_idx > 0:  # 段落之间的换行
            line_count += 1
        
        current_width = 0
        for char in paragraph:
            char_width = font.getbbox(char)[2]
            if current_width + char_width > max_width and current_width > 0:
                line_count += 1
                current_width = char_width
            else:
                current_width += char_width
    
    return line_count * line_height
    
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
    """分割封面和正文内容"""
    max_width, max_height = text_area_dims
    cover_text = []
    remaining_text = []
    current_height = 0
    
    for i, paragraph in enumerate(all_body_paragraphs):
        # 计算段落高度
        para_height = get_text_height(paragraph, font, max_width)
        
        if current_height + para_height <= max_height:
            cover_text.append(paragraph)
            current_height += para_height
        else:
            # 剩余段落
            remaining_text = all_body_paragraphs[i:]
            break
    
    if not remaining_text:
        remaining_text = []
    
    return "\n".join(cover_text), "\n".join(remaining_text)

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
    """将文本分割成多页"""
    if not text:
        return []
    
    max_width, max_height = text_area_dims
    pages = []
    
    # 按段落分割
    paragraphs = text.split('\n')
    current_page = []
    current_height = 0
    
    for paragraph in paragraphs:
        if not paragraph.strip():  # 空段落
            continue
            
        para_height = get_text_height(paragraph, font, max_width)
        
        if current_height + para_height <= max_height:
            current_page.append(paragraph)
            current_height += para_height
        else:
            # 如果当前段落太长，需要分割
            if not current_page and para_height > max_height:
                # 段落太长，需要按句子分割
                sentences = split_into_sentences(paragraph)
                sentence_page = []
                sentence_height = 0
                
                for sentence in sentences:
                    sent_height = get_text_height(sentence, font, max_width)
                    if sentence_height + sent_height <= max_height:
                        sentence_page.append(sentence)
                        sentence_height += sent_height
                    else:
                        if sentence_page:
                            pages.append("".join(sentence_page))
                        sentence_page = [sentence]
                        sentence_height = sent_height
                
                if sentence_page:
                    current_page = sentence_page
                    current_height = sentence_height
            else:
                # 保存当前页
                if current_page:
                    pages.append("\n".join(current_page))
                current_page = [paragraph]
                current_height = para_height
    
    # 保存最后一页
    if current_page:
        pages.append("\n".join(current_page))
    
    return pages

def add_line_breaks_for_rules(text):
    """在特定关键词前添加换行符"""
    # 修正正则表达式
    patterns = [
        (r'(?<=[。！？])\s*(?=首先[，、])', '\n'),  # 首先前换行
        (r'(?<=[。！？])\s*(?=其次[，、])', '\n'),  # 其次前换行
        (r'(?<=[。！？])\s*(?=然后[，、])', '\n'),  # 然后前换行
        (r'(?<=[。！？])\s*(?=最后[，、])', '\n'),  # 最后前换行
        (r'(?<=[。！？])\s*(?=\d+[\.、])', '\n'),   # 数字列表前换行
    ]
    
    processed_text = text
    for pattern, replacement in patterns:
        processed_text = re.sub(pattern, replacement, processed_text)
    
    # 清理多余的空行
    processed_text = re.sub(r'\n\n+', '\n', processed_text)
    
    return processed_text.strip()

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