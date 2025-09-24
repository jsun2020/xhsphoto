# Gemini CLI Runner Script

This document contains a sequence of instructions to be executed by Gemini CLI to bootstrap and run the project.

---
**Task 1: Project Scaffolding**

[LOG "Task 1: Creating initial project structure and files."]
[READ Prd.md]
[READ rules.md]

[WRITE main.py "
# main.py - AI Social Media Image Generator
# This script will be implemented based on Prd.md and rules.md
import os

def main():
    print('Project Initialized. Ready for implementation.')

if __name__ == '__main__':
    main()
"]

[WRITE llm_handler.py "
# llm_handler.py - Module for LLM interactions
# TODO: Implement API calls to DeepSeek
"]

[WRITE config.json "
{
  \"theme\": \"dark\",
  \"backgroundImage\": \"assets/background_dark.png\",
  \"primaryColor\": \"#FFFFFF\",
  \"highlightColor\": \"#00FF00\",
  \"fontFamily\": \"'Helvetica Neue', sans-serif\"
}
"]

[COMMIT "feat: Initial project scaffolding"]

---
**Task 2: Execute Core Logic**

[LOG "Task 2: Running the image generation script."]
[RUN python main.py content.txt]

---
**Task 3: Iterative Debugging (Example)**

[LOG "Task 3: Analyzing output and suggesting fixes."]
The text in `output/01_content.png` is overflowing its container. Analyze the contents of `templates/style.css` and the logic in `main.py` that estimates character count. Propose a modification to the CSS `font-size` or the character count algorithm to fix this layout issue.