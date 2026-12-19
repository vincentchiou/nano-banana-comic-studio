# Comic Studio Skill

Version 1.0.0

Create comics, manga, webtoons, and yonkoma from a story brief. The workflow plans a storyboard, prepares character references, generates clean artwork with the built-in OpenAI ImageGen tool, adds readable lettering, and assembles pages or a vertical webtoon.

## Workflow

1. Choose the format, art style, aspect ratio, dialogue language, and lettering mode.
2. Write and review `storyboard.json` before generating character sheets.
3. Generate and review a reference sheet for each recurring character.
4. Generate each panel with the built-in `image_gen` tool. Pass local character reference paths for recurring characters and save outputs under the comic project directory.
5. Use `scripts/assemble_comic.py` to add lettering and assemble the final pages or PDF.

## Project files

- `SKILL.md` contains the full workflow and safety requirements.
- `references/styles-and-layouts.md` contains art-style, layout, and prompt templates.
- `scripts/assemble_comic.py` handles lettering and assembly.

No external image API key is required. Keep all comic assets inside `comics/<project-slug>/`.
