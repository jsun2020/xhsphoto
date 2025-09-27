**Timestamp: 2025-09-27 11:00:00**
* **User Prompt:** "The line break logic for the content text is incorrect..."
* **Gemini Action:**
    *   **Analysis:** The line break logic was being applied globally instead of on a per-page basis. This caused incorrect formatting.
    *   **`main.py`:** Removed the incorrect `preprocess_text` function.
    *   **`image_generator.py`:** Added a new `add_line_breaks_for_rules` function with an improved regular expression to handle specific formatting cues (e.g., '首先,', '1.'). Modified `create_body_page` to call this function just before rendering the text for each page.
* **Result:** The line break logic is now correctly applied on a per-page basis, ensuring that transitional words and list items start on a new line as intended.