from PIL import Image, ImageDraw, ImageFont
import os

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

TITLE_FONT_SIZE = 70
BODY_FONT_SIZE = 36
LINE_SPACING = 28

def draw_justified_text(draw, pos, text, font, fill, max_width):
    """Draws justified text in a given bounding box, character by character."""
    # 1. Wrap text into lines
    lines = []
    line = ""
    for char in text:
        if font.getbbox(line + char)[2] <= max_width:
            line += char
        else:
            lines.append(line)
            line = char
    lines.append(line)

    # 2. Draw each line
    y = pos[1]
    for i, line in enumerate(lines):
        x = pos[0]
        line_width = font.getbbox(line)[2]

        # Justify all lines except the last one
        if i < len(lines) - 1 and len(line) > 1:
            total_space_to_add = max_width - line_width
            space_to_add = total_space_to_add / (len(line) - 1)

            for char in line:
                draw.text((x, y), char, font=font, fill=fill)
                x += font.getbbox(char)[2] + space_to_add
        else:
            # Draw last line left-aligned
            draw.text((x, y), line, font=font, fill=fill)

        y += font.getbbox(line)[3] + LINE_SPACING

def wrap_text(text, font, max_width):
    """Wraps text to fit into the max_width."""
    lines = []
    words = text.split(' ')
    current_line = ''
    for word in words:
        if font.getbbox(current_line + word)[2] <= max_width:
            current_line += word + ' '
        else:
            lines.append(current_line.strip())
            current_line = word + ' '
    lines.append(current_line.strip())
    return lines

def split_text_into_pages(text, font, text_area_dims):
    """More robustly splits text into pages, aware of Chinese characters."""
    max_width, max_height = text_area_dims
    pages = []
    current_page_lines = []
    current_height = 0

    # Process each paragraph separately
    for paragraph in text.split('\n'):
        if not paragraph.strip():
            continue

        # Character-by-character wrapping for better CJK support
        current_line = ""
        for char in paragraph:
            if font.getbbox(current_line + char)[2] <= max_width:
                current_line += char
            else:
                current_page_lines.append(current_line)
                current_line = char
        current_page_lines.append(current_line) # Add the last line of the paragraph

    # Paginate the collected lines
    paginated_lines = []
    for line in current_page_lines:
        line_height = font.getbbox(line)[3] - font.getbbox(line)[1]
        if current_height + line_height + LINE_SPACING > max_height:
            pages.append("\n".join(paginated_lines))
            paginated_lines = []
            current_height = 0
        
        paginated_lines.append(line)
        current_height += line_height + LINE_SPACING

    if paginated_lines:
        pages.append("\n".join(paginated_lines))
    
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
    wrapped_cover_body = "\n".join(wrap_text(cover_body_text, body_font, COVER_BODY_TEXT_AREA[2] - COVER_BODY_TEXT_AREA[0]))
    draw.text((COVER_BODY_TEXT_AREA[0], COVER_BODY_TEXT_AREA[1]), wrapped_cover_body, font=body_font, fill="#333333", spacing=LINE_SPACING)

    base.save(output_path)
    print(f"Generated corrected cover: {output_path}")

def create_body_page(text, template_path, output_path):
    """Generates a content page."""
    base = Image.open(template_path).convert('RGBA')
    draw = ImageDraw.Draw(base)
    font = ImageFont.truetype(FONT_PATH, BODY_FONT_SIZE)

    draw.text((BODY_TEXT_AREA[0], BODY_TEXT_AREA[1]), text, font=font, fill="#333333", spacing=LINE_SPACING)

    base.save(output_path)
    print(f"Generated: {output_path}")

def create_back_cover(text, template_path, output_path):
    """Generates the back cover image with manual centering."""
    base = Image.open(template_path).convert('RGBA')
    draw = ImageDraw.Draw(base)
    font = ImageFont.truetype(FONT_PATH, BODY_FONT_SIZE)

    # Manual centering
    text_width, text_height = draw.textbbox((0, 0), text, font=font)[2:]
    area_width = BACK_COVER_TEXT_AREA[2] - BACK_COVER_TEXT_AREA[0]
    x_pos = BACK_COVER_TEXT_AREA[0] + (area_width - text_width) / 2
    y_pos = BACK_COVER_TEXT_AREA[1]

    draw.text((x_pos, y_pos), text, font=font, fill="#333333", spacing=LINE_SPACING)

    base.save(output_path)
    print(f"Generated: {output_path}")