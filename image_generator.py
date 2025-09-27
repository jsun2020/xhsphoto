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
    绘制带样式的文本，支持两端对齐、加粗、红色高亮等样式
    """
    # 获取实际行高
    bbox = font.getbbox("国")
    char_height = bbox[3] - bbox[1]
    line_height = char_height + 16  # LINE_SPACING = 16
    
    # --- 1. 解析样式标签 ---
    styled_tokens = []
    current_pos = 0
    is_red = False
    is_bold = False
    
    # 预处理VIEWPOINT标签，确保前面有换行
    if '<VIEWPOINT>' in text and not '\n<VIEWPOINT>' in text:
        text = text.replace('<VIEWPOINT>', '\n<VIEWPOINT>')
    
    text_len = len(text)
    
    while current_pos < text_len:
        # 检查各种标签
        remaining = text[current_pos:]
        
        if remaining.startswith('<RED>'):
            is_red = True
            current_pos += 5
        elif remaining.startswith('</RED>'):
            is_red = False
            current_pos += 6
        elif remaining.startswith('<BOLD>'):
            is_bold = True
            current_pos += 6
        elif remaining.startswith('</BOLD>'):
            is_bold = False
            current_pos += 7
        elif remaining.startswith('<VIEWPOINT>'):
            styled_tokens.append(('<VIEWPOINT>', False, False))
            current_pos += 11
        elif remaining.startswith('</VIEWPOINT>'):
            current_pos += 12
        elif remaining.startswith('SOP'):
            # SOP 总是加粗
            styled_tokens.append(('SOP', True, is_red))
            current_pos += 3
        elif text[current_pos] == '\n':
            styled_tokens.append(('\n', False, False))
            current_pos += 1
        else:
            # 普通字符
            styled_tokens.append((text[current_pos], is_bold, is_red))
            current_pos += 1
    
    # --- 2. 分行处理 ---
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
        token_width = current_font.getbbox(token)[2] if token else 0
        
        # 检查是否需要换行
        if current_width + token_width > max_width and current_line:
            lines.append(current_line)
            current_line = [(token, bold, red)]
            current_width = token_width
        else:
            current_line.append((token, bold, red))
            current_width += token_width
    
    if current_line:
        lines.append(current_line)
    
    # --- 3. 处理标点符号不能在行首的规则 ---
    punctuation = ('。', '，', '、', '！', '？', '：', '；', '.', ',', '!', '?', ':', ';', '）', ')', '」', '"')
    opening_punct = ('（', '(', '「', '"', '"')
    
    corrected_lines = []
    
    for i, line in enumerate(lines):
        # 跳过特殊行
        if line and line[0][0] in ('\n', '<VIEWPOINT>'):
            corrected_lines.append(line)
            continue
        
        # 检查行首是否为标点
        while line and line[0][0] in punctuation:
            # 将标点移到上一行末尾
            moved = False
            for j in range(len(corrected_lines) - 1, -1, -1):
                if corrected_lines[j] and corrected_lines[j][0][0] not in ('\n', '<VIEWPOINT>'):
                    corrected_lines[j].append(line.pop(0))
                    moved = True
                    break
            if not moved:
                break  # 无法移动，保持原样
        
        # 检查行尾是否为开启标点
        if corrected_lines and line:
            last_line = corrected_lines[-1]
            if last_line and last_line[0][0] not in ('\n', '<VIEWPOINT>'):
                while last_line and last_line[-1][0] in opening_punct and line:
                    # 将开启标点后的字符移到同一行
                    last_line.append(line.pop(0))
                    if not line:
                        break
        
        if line:  # 只添加非空行
            corrected_lines.append(line)
    
    # --- 4. 绘制文本 ---
    y = pos[1]
    
    for i, line in enumerate(corrected_lines):
        # 处理特殊行
        if line and line[0][0] in ('\n', '<VIEWPOINT>'):
            y += 16  # LINE_SPACING
            continue
        
        x = pos[0]
        
        # 计算行宽
        line_width = 0
        for token, bold, red in line:
            current_font = bold_font if bold else font
            line_width += current_font.getbbox(token)[2] if token else 0
        
        # 计算字间距（两端对齐）
        space_to_add = 0
        if i < len(corrected_lines) - 1 and len(line) > 1:
            next_line = corrected_lines[i + 1] if i + 1 < len(corrected_lines) else None
            # 检查下一行是否是段落结束
            if next_line and next_line[0][0] not in ('\n', '<VIEWPOINT>'):
                # 只有当行宽超过70%时才进行两端对齐
                if line_width > 0.7 * max_width:
                    total_space = max_width - line_width
                    if total_space > 0 and total_space < 100:  # 防止间距过大
                        space_to_add = total_space / (len(line) - 1)
        
        # 绘制每个字符
        for token, bold, red in line:
            if token:  # 确保token不为空
                current_font = bold_font if bold else font
                current_fill = "#FF0000" if red else default_fill
                draw.text((x, y), token, font=current_font, fill=current_fill)
                token_width = current_font.getbbox(token)[2]
                x += token_width + space_to_add
        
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
    """
    在特定关键词和列表项前添加换行符
    """
    import re
    
    # 保护已有的换行，避免产生多余空行
    text = re.sub(r'\n+', '\n', text)
    
    # 定义需要在前面加换行的模式
    patterns = [
        # 数字列表项（1. 2. 3. 等）- 确保前面有句号
        (r'([。！？])\s*(\d+\.\s*)', r'\1\n\2'),
        (r'([。！？])\s*(\d+、\s*)', r'\1\n\2'),
        # 顺序词 - 只在句子结束后
        (r'([。！？])\s*(首先[，、])', r'\1\n\2'),
        (r'([。！？])\s*(其次[，、])', r'\1\n\2'),
        (r'([。！？])\s*(然后[，、])', r'\1\n\2'),
        (r'([。！？])\s*(最后[，、])', r'\1\n\2'),
    ]
    
    result = text
    for pattern, replacement in patterns:
        result = re.sub(pattern, replacement, result)
    
    # 清理多余的空白
    result = re.sub(r'\n\s+', '\n', result)  # 删除换行后的空格
    result = re.sub(r'^\n+', '', result)     # 删除开头的空行
    result = re.sub(r'\n+$', '', result)     # 删除结尾的空行
    result = re.sub(r'\n{3,}', '\n\n', result)  # 最多两个连续换行
    
    return result.strip()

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