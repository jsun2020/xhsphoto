# Operation Manual: AI Social Media Image Generator

## 1. Environment Setup

### Prerequisites
- Python 3.9 or higher
- Git

### Installation Steps
1.  **Clone the Repository:**
    ```bash
    git clone <your_repository_url>
    cd <repository_name>
    ```

2.  **Create a Virtual Environment (Recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install Python Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```
    *(Note: You will need to create a `requirements.txt` file containing `requests`, `python-dotenv`, etc.)*

4.  **Install Playwright Browsers:**
    ```bash
    playwright install
    ```

## 2. Configuration

1.  **Set API Key:** This project requires an API key from DeepSeek or a similar LLM provider. Set it as an environment variable.
    ```bash
    export DEEPSEEK_API_KEY="your_api_key_here"
    ```
    *Tip: To make this permanent, add the line above to your `~/.bashrc`, `~/.zshrc`, or use a `.env` file.*

2.  **Customize `config.json`:** Open the `config.json` file to tweak the visual style.
    ```json
    {
      "theme": "dark",
      "backgroundImage": "assets/background_dark.png",
      "primaryColor": "#FFFFFF",
      "highlightColor": "#00FF00",
      "fontFamily": "'Helvetica Neue', sans-serif"
    }
    ```

## 3. Input File Format

Create a `content.txt` file with your text. Use the following syntax:
- Use `---` to separate the cover page content from the main content.
- The first two lines of the file are the cover page title and subtitle.
- Use `#` to start a new content page with a title.
- Use `**text**` to manually highlight specific words or phrases. This will override the AI's suggestions.

## 4. Running the Script

To generate the images, run the following command from your terminal:
```bash
python main.py content.txt

## 5. Automatic Title Formatting

The script includes several automatic formatting features for the cover page title to ensure a high-quality visual output:

*   **Automatic Uppercase:** All English letters in your title will be automatically converted to uppercase. For example, a title like "My new post" will be rendered as "MY NEW POST".
*   **Automatic Wrapping and Justification:** The title will automatically wrap to fit within the designated title area on the cover image. The text will also be justified, meaning that the space between characters is adjusted to create a clean, block-like appearance.