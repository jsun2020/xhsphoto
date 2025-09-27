import os
import json
from image_generator import (
    create_cover,
    create_body_page,
    create_back_cover,
    split_text_into_pages,
    split_cover_and_body,
    add_line_breaks_for_rules,
    BODY_TEXT_AREA,
    COVER_BODY_TEXT_AREA,
    BODY_FONT_SIZE,
    FONT_PATH
)
from PIL import ImageFont
from llm_handler import get_styled_text_data

def read_content(file_path='测试文本.txt'):
    """读取文本内容"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

def apply_styling_markup(text, golden_sentences, bold_phrases, viewpoint_statements):
    """应用样式标记到文本"""
    # 先应用viewpoint标签（因为它们需要换行）
    for sentence in viewpoint_statements:
        if sentence in text:
            # 在viewpoint语句前添加换行
            text = text.replace(sentence, f"\n<VIEWPOINT>{sentence}</VIEWPOINT>")
    
    # 应用bold标签
    for phrase in bold_phrases:
        if phrase in text and f"<BOLD>{phrase}</BOLD>" not in text:
            text = text.replace(phrase, f"<BOLD>{phrase}</BOLD>")
    
    # 应用red标签到金句
    for sentence in golden_sentences:
        if sentence in text and f"<RED>{sentence}</RED>" not in text:
            # 避免标记已经在其他标签内的文本
            text = text.replace(sentence, f"<RED>{sentence}</RED>")
    
    return text

def main():
    # 加载配置
    with open('config.json', 'r', encoding='utf-8') as f:
        config = json.load(f)

    output_dir = 'output'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    else:
        # 清理旧文件
        for file in os.listdir(output_dir):
            if file.endswith('.png'):
                os.remove(os.path.join(output_dir, file))

    # --- 定义路径 ---
    cover_template_path = 'template/Cover_template.png'
    body_template_path = 'template/body_template.png'
    back_cover_template_path = 'template/Back_cover_template.png'
    avatar_path = config.get('character_portrait_path', 'template/people.png')

    # --- 读取和处理内容 ---
    full_content = read_content()
    
    # 1. 获取AI样式数据
    golden_sentences, bold_phrases, viewpoint_statements = get_styled_text_data(full_content)
    
    # 2. 分割内容
    lines = [line.strip() for line in full_content.split('\n') if line.strip()]
    
    if len(lines) < 2:
        print("错误：文本内容不足")
        return
    
    title = lines[0]
    all_body_paragraphs = lines[1:]  # 保留所有段落，包括最后一段
    
    # 3. 加载字体
    try:
        body_font = ImageFont.truetype(FONT_PATH, BODY_FONT_SIZE)
    except IOError:
        print(f"字体文件未找到：'{FONT_PATH}'，使用默认字体")
        body_font = ImageFont.load_default()
    
    # 4. 计算封面和正文的分割
    cover_body_text_area_dims = (
        COVER_BODY_TEXT_AREA[2] - COVER_BODY_TEXT_AREA[0],
        COVER_BODY_TEXT_AREA[3] - COVER_BODY_TEXT_AREA[1]
    )
    
    # 将段落合并为文本
    full_body_text = "\n".join(all_body_paragraphs)
    
    # 应用换行规则
    formatted_text = add_line_breaks_for_rules(full_body_text)
    
    # 分割封面和正文
    raw_cover_body, raw_remaining_body = split_cover_and_body(
        formatted_text.split('\n'),
        body_font,
        cover_body_text_area_dims
    )
    
    # 5. 分页处理
    body_text_area_dims = (
        BODY_TEXT_AREA[2] - BODY_TEXT_AREA[0],
        BODY_TEXT_AREA[3] - BODY_TEXT_AREA[1]
    )
    
    raw_pages = split_text_into_pages(raw_remaining_body, body_font, body_text_area_dims)
    
    # 6. 应用样式标记
    marked_up_cover_body = apply_styling_markup(raw_cover_body, golden_sentences, bold_phrases, viewpoint_statements)
    marked_up_pages = [apply_styling_markup(page, golden_sentences, bold_phrases, viewpoint_statements) for page in raw_pages]
    
    # 7. 生成图片
    print(f"生成封面...")
    create_cover(
        title=title,
        cover_body_text=marked_up_cover_body,
        template_path=cover_template_path,
        avatar_path=avatar_path,
        output_path=os.path.join(output_dir, 'sop_1.png')
    )
    
    # 生成内容页
    for i, page_text in enumerate(marked_up_pages):
        print(f"生成第 {i+2} 页...")
        create_body_page(
            text=page_text,
            template_path=body_template_path,
            output_path=os.path.join(output_dir, f'sop_{i+2}.png')
        )
    
    # 8. 生成封底
    print(f"生成封底...")
    total_pages = len(marked_up_pages) + 2
    create_back_cover(
        name=config['name'],
        core_keyword=config['core_keyword'],
        character_portrait_path=avatar_path,
        template_path=back_cover_template_path,
        output_path=os.path.join(output_dir, f'sop_{total_pages}.png')
    )
    
    print(f"\n✅ 图片生成完成！共生成 {total_pages} 页")
    print(f"输出目录：{output_dir}")

if __name__ == '__main__':
    main()