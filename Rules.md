# Project Rules & Design Patterns

This document contains key architectural principles and design patterns that must be followed throughout the project.

## Rule 1: Configuration-Driven Design
- **Principle:** All stylistic, environmental, and behavioral settings must be stored in `config.json`. Code must not contain hardcoded values for colors, fonts, file paths, or API endpoints.
- **Implementation:** The `main.py` script must read this configuration file at startup and use its values to drive its behavior.

## Rule 2: Graceful Fallback for AI Features
- **Principle:** External AI services (like the LLM for highlighting) can be unreliable. The system must remain functional even if these services fail.
- **Implementation:** The LLM-based highlighting is the primary method. However, the script must fully support a manual Markdown override (`**text**`). If the LLM API call fails (e.g., network error, invalid API key), the script should log a warning and proceed without automatic highlighting, relying only on the manual syntax.

## Rule 3: Atomic & Descriptive Git Commits
- **Principle:** The project's version history must be clear and meaningful.
- **Implementation:** Each commit should represent a single logical change (e.g., "feat: Implement LLM handler," "fix: Correct CSS for text overflow," "docs: Update manual.md").

## Rule 4: Idempotent Script Execution
- **Principle:** Running the script multiple times with the same inputs must always yield the identical result.
- **Implementation:** The main script must systematically clear the `output/` directory before generating new images. This prevents orphaned files from previous runs and ensures a clean state for every execution.

## Rule 5: Secure Secret Management
- **Principle:** Sensitive data, especially API keys, must never be committed to version control.
- **Implementation:** The script must read the `DEEPSEEK_API_KEY` from a system environment variable. The `manual.md` and inline code comments will guide the user on how to set this variable.