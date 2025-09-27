# Product Requirements Document: AI Social Media Image Generator

## Part 1: Product Roadmap (Version 2.0 - Final)

**Core Mission:**
To create an AI-driven engine that automatically transforms any text manuscript into a stylized set of social media images.

**User Persona:**
* **User:** "大康," a content creator who values both efficiency and aesthetic quality.
* **Pain Point:** The manual process of converting in-depth articles into visually appealing multi-image carousels for social media is tedious, time-consuming, and lacks intelligent, personalized aesthetic support.

**V1: Minimum Viable Product (MVP):**
* **Goal:** To deliver a powerful, intelligently-driven, and highly configurable automated image generation tool.
    1.  **Dual Template Support:** Provides two core HTML/CSS templates: a "Cover Page" and a "Content Page."
    2.  **Configuration-Driven (`config.json`):** Allows users to customize template styles by modifying a JSON file, including:
        * Selecting a predefined theme (e.g., "light" / "dark").
        * Specifying the path to a background image.
        * Defining primary and highlight text colors.
    3.  **Intelligent Tri-Style Highlighting:**
        * **Primary Mode:** The script automatically calls an external Large Language Model (LLM) API to identify and extract "golden sentences" (for red highlighting), "bold phrases" (for black bolding), and "viewpoint statements" (which start on a new line) from the text.
        * **Fallback Mode:** Supports Markdown syntax `**text**` for manual highlighting, which overrides the LLM's automatic identification.
    4.  **Smart Content Pagination and Formatting:**
        *   **Sentence-Boundary Splitting:** The script estimates the character capacity of a single page and intelligently splits content at sentence boundaries to avoid cutting off sentences.
        *   **Rule-Based Line Breaks:** Before rendering each page, the script automatically inserts newlines before specific markers (e.g., "首先,", "1.", "一、") to ensure proper formatting for lists and transitional phrases.
        *   **Advanced Typographic Rules:** The text rendering engine now incorporates several advanced rules for a more polished layout:
            *   **Word-Wrapping:** Prevents specific keywords (e.g., "SOP") from being split across lines.
            *   **Smart Justification:** Left-aligns short lines of text to avoid awkward spacing.
            *   **Dangling Punctuation:** Prevents lines from starting with punctuation marks.
            *   **Consistent Spacing:** Ensures that the spacing between paragraphs is consistent with the line spacing.
    5.  **Core Generation Flow:** Utilizes Gemini CLI to invoke the Playwright MCP for screenshotting, saving the output in sequential order.
    6.  **Complete Engineering Deliverables:** Includes all required documentation (`manual.md`, `dev_log.md`, `experience.md`) and a clean, well-documented Git commit history.
    7.  **Automatic Title Formatting:**
        *   **Uppercase Conversion:** All English letters in the title are automatically converted to uppercase.
        *   **Text Justification:** The title text is automatically wrapped and justified within the predefined boundaries.

**V2 & Future Releases:**
* **Goal:** To evolve from a powerful command-line tool into an accessible product service.
    1.  **Graphical User Interface (GUI):** Develop a web-based interface for intuitive template and configuration adjustments.
    2.  **Template Marketplace:** Enable users to upload, share, and download different design templates.
    3.  **Multi-Platform Adaptation:** One-click generation of image sets tailored to the dimensions and styles of different social media platforms (e.g., Instagram, LinkedIn).

## Part 2: Selected MVP Prototype & Design Rationale

**Selected Prototype: 方案二：信息流 (Information Flow)**
+------------------------------------------------------+
| [帮助老板们从1-10打造自运转团队] ☰            |
+------------------------------------------------------+
|                                                      |
|   [////////////////////////////////////////////////]   |
|   [//////////////// Photo ////////////////////////]   |
|   [////////////////////////////////////////////////]   |
|   [////////////////////////////////////////////////]   |
|                                                      |
|                     大康总 讲                      |
|                      S O P                         |
|                                                      |
|  --------------------------------------------------  |
|   关注我 一起共同用sop建设高效组织                 |
+------------------------------------------------------+
// FIG 1: COVER PAGE (config.json: theme='dark')

+------------------------------------------------------+
| [不是所有的业务都需要SOP]                      |
+------------------------------------------------------+
|                                                      |
|  这是一个至关重要的问题，因为有效的SOP可以       |
|  提高工作效率、确保一致性，并降低风险。    |
|                                                      |
|  通常，你可以考虑以下因素来确定哪些流程需要SOP:  |
|                                                      |
|  1. 复杂性：复杂的流程通常更容易出错，需要    |
|     更多的协调和管理。                             |
|                                                      |
+------------------------------------------------------+
// FIG 2: CONTENT PAGE (LLM-identified highlights)


**Design Rationale:**
This design is clean, modern, and highly readable, making it perfect for knowledge-based content.

* **Header Bar:** The header on both cover and content pages provides a consistent branding element and context for each slide. The hamburger menu icon (`☰`) hints at future functionality (V2).
* **Visual Hierarchy:** The cover page uses strong visual hierarchy, with the photo as the focal point, followed by the large, stylized "SOP" title. The content page prioritizes the text, using bolding and color (as defined in `config.json`) to draw attention to key phrases identified by the LLM.
* **Scalability:** The simple, card-based layout is robust. It can handle varying amounts of text and is easily adaptable for different themes (light/dark) or background images, aligning perfectly with our `config.json`-driven approach.

## Part 3: Architecture Design Blueprint

### Core Backend Flowchart (Mermaid)

```mermaid
sequenceDiagram
    participant User as User/Gemini CLI
    participant Script as main.py
    participant Config as config.json
    participant Template as HTML/CSS
    participant LLM as DeepSeek API
    participant Browser as Playwright MCP

    User->>Script: Execute with input file
    Script->>Config: Read style and API key
    Script->>Template: Read HTML/CSS templates
    loop For each text chunk
        Script->>LLM: Send text chunk for analysis
        LLM-->>Script: Return "golden sentences", "bold phrases", and "viewpoint statements"
        Script->>Script: Inject text & highlights into HTML
        User->>Browser: Take screenshot of updated HTML
        Browser-->>User: Return image data
        Script->>Script: Save image to output/
    end
```
Component Interaction
main.py (Main Script): The orchestrator. It parses command-line arguments, reads config.json, manages the main loop for processing text, calls the LLM API, formats the HTML, and invokes Playwright via shell commands.

config.json (Configuration File): A static JSON file. It is read once at the start by main.py to get all necessary settings. It has no active logic.

llm_handler.py (New Module): This new module will be created to handle all interactions with the DeepSeek API. It will contain functions like get_golden_sentences(text). main.py will call functions from this module. This isolates the external dependency.

templates/ (Existing Directory): Contains cover.html, content.html, and style.css. main.py will read these files as strings and use string replacement or a templating engine (like Jinja2) to inject content.

playwright_mcp (External Tool): Invoked from main.py using Python's subprocess module. main.py will pass the path to the dynamically generated HTML file and the desired output path as arguments.

Technology Selection & Risks
Key Technology:

Python 3.9+: For scripting, file I/O, and API requests.

Playwright MCP: As required by the prompt for browser automation and screenshotting.

DeepSeek API: For the intelligent highlighting feature. A Python requests library will be used for this.

(Optional) Jinja2: A templating library for Python to make injecting content into HTML cleaner than simple string replacement.

Potential Risks & Mitigation:

Risk: LLM API failure or inconsistent results.

Mitigation: Implement robust error handling (try-except blocks) for all API calls. The script will log errors and fall back to using only the manual **...** highlighting if the API is unavailable.

Risk: Precise CSS replication of the reference image is difficult and time-consuming.

Mitigation: Adopt a "visually-driven TDD" approach. Use Gemini CLI's multimodal capabilities to compare the output image with the reference and suggest specific CSS adjustments in an iterative loop.

Risk: Managing API keys securely.

Mitigation: The manual.md will explicitly instruct the user to load the API key from an environment variable (DEEPSEEK_API_KEY) rather than hardcoding it in config.json. The script will be coded to read from this environment variable.