# Operation Manual

This project is now documented in the `Readme.md` file.

Please refer to `Readme.md` for complete and up-to-date instructions on how to set up and run the project.

## Quick Setup Commands

1.  **Install Python Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Install Playwright Browsers:**
    ```bash
    playwright install
    ```

3.  **Set AI API Key (if using LLM features):**
    This project may require an API key from an LLM provider. Set it as an environment variable.
    ```bash
    # On Linux/macOS
    export DEEPSEEK_API_KEY="your_api_key_here"

    # On Windows (Command Prompt)
    set DEEPSEEK_API_KEY="your_api_key_here"

    # On Windows (PowerShell)
    $env:DEEPSEEK_API_KEY="your_api_key_here"
    ```
