**Timestamp: 2025-09-27 13:00:00**
* **User Prompt:** "As shown in the figure:C:\Users\body_issues_9.png, \"SOP\", as the core keyword of the article, cannot be split into two lines..."
* **Gemini Action:**
    *   **Analysis:** The text rendering logic needed to be enhanced to handle more advanced typographic rules.
    *   **`image_generator.py`:** Rewrote the `draw_styled_and_justified_text` function to incorporate several new rules:
        *   **Word Wrapping:** The keyword "SOP" is now treated as an unbreakable unit.
        *   **Smart Justification:** Short lines are now left-aligned instead of justified to prevent awkward spacing.
        *   **Dangling Punctuation:** A post-processing step was added to prevent lines from starting with punctuation marks.
* **Result:** The text layout is now more typographically correct and visually polished.