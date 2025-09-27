**Timestamp: 2025-09-27 15:00:00**
* **User Prompt:** "still the same issue,I think you didn't find the root cause..."
* **Gemini Action:**
    *   **Analysis:** The root cause of the missing text was an inconsistent height calculation between the text measurement and text drawing functions. The `get_sentence_height` and `get_paragraph_height` functions were using an inaccurate method to calculate line heights, which caused the page splitting logic to make incorrect decisions.
    *   **`image_generator.py`:** Refactored the `get_sentence_height` and `get_paragraph_height` functions to use the same line height calculation as the `draw_styled_and_justified_text` function, ensuring consistency. Also restored the full `image_generator.py` file which was accidentally overwritten in a previous step.
* **Result:** The text measurement is now consistent with the text rendering, which should permanently fix the missing text issue.