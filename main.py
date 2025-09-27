import os
import json
import shutil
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

def read_content(file_path='content.txt'):
    """读取文本内容"""
    with open(file_path, 'r', encoding='utf-8') as f:
        return f.read()

def apply_styling_markup(text, golden_sentences, bold_phrases, viewpoint_statements):
    """
    应用样式标记到文本（安全版本）
    """
    if not text:
        return text
    
    result = text
    
    # 1. 应用viewpoint标签（需要换行）
    for sentence in viewpoint_statements:
        if sentence and sentence in result:
            # 确保不重复标记
            if f"<VIEWPOINT>{sentence}</VIEWPOINT>" not in result:
                result = result.replace(sentence, f"<VIEWPOINT>{sentence}</VIEWPOINT>")
    
    # 2. 应用bold标签（对短语）
    for phrase in bold_phrases:
        if phrase and phrase in result:
            # 避免重复标记
            if f"<BOLD>{phrase}</BOLD>" not in result:
                # 使用更安全的方法检查是否在其他标签内
                # 临时移除已标记的部分来避免嵌套
                temp_result = result
                viewpoint_sections = []
                
                # 提取VIEWPOINT部分
                import re
                viewpoint_pattern = r'<VIEWPOINT>.*?</VIEWPOINT>'
                viewpoint_matches = re.findall(viewpoint_pattern, temp_result)
                
                # 检查phrase是否在viewpoint部分
                in_viewpoint = False
                for match in viewpoint_matches:
                    if phrase in match:
                        in_viewpoint = True
                        break
                
                if not in_viewpoint:
                    result = result.replace(phrase, f"<BOLD>{phrase}</BOLD>")
    
    # 3. 应用red标签（对完整句子）
    for sentence in golden_sentences:
        if sentence and sentence in result:
            # 避免重复标记
            if f"<RED>{sentence}</RED>" not in result:
                # 检查是否在其他标签内
                import re
                viewpoint_pattern = r'<VIEWPOINT>.*?</VIEWPOINT>'
                viewpoint_matches = re.findall(viewpoint_pattern, result)
                
                in_viewpoint = False
                for match in viewpoint_matches:
                    if sentence in match:
                        in_viewpoint = True
                        break
                
                if not in_viewpoint:
                    result = result.replace(sentence, f"<RED>{sentence}</RED>")
    
    return result

import shutil

def main():
    # Load config
    with open('config.json', 'r', encoding='utf-8') as f:
        config = json.load(f)

    output_dir = 'output'
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)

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