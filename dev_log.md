

**Timestamp: 2025-09-27 10:00:00**
* **User Prompt:** "ok,I rollback to V2.2 which is correct paragraphs and text split logic,we start here again,now you should try to call deepseek LLM to handle the red highlight and black bold text logic,you can learning it from C:\Users\highlight_bold_example.md..."
* **Gemini Action:**
    *   **Analysis:** Re-implemented the AI-powered styling feature based on user-provided examples and principles.
    *   **`requirements.txt`:** Added the `openai` library to support function calling with the DeepSeek API.
    *   **`llm_handler.py`:** Replaced the simple LLM call with a more sophisticated one using the "Function Calling" feature. Created a detailed prompt instructing the DeepSeek model to identify and return both `golden_sentences` and `bold_phrases` in a structured JSON format.
    *   **`main.py`:** Updated the main script to call the new `get_styled_text_data` function. Added an `apply_styling_markup` function to wrap the identified text in `<RED>` and `<BOLD>` tags before passing it to the image generator.
    *   **`image_generator.py`:** Replaced the old text drawing logic with a new `draw_styled_and_justified_text` function. This function parses the marked-up text, using a state machine to apply red coloring and bold fonts dynamically while handling line wrapping. Restored the text splitting logic (`split_text_into_pages`, `split_cover_and_body`, and helpers) to the V2.2 state.
* **Result:** The application can now automatically analyze input text and apply two distinct styles (red highlights for key sentences, black bolding for keywords) during image generation, as per the user's request.