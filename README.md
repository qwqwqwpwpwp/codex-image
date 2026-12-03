<p align="right"><b>English</b> | <a href="README.zh-CN.md">简体中文</a></p>

# codex-image

Generate one image with the image generation feature of the Codex CLI (`codex exec`) and save it to a given path. If a file with that name already exists, the old one is renamed to `_v1`, `_v2`, … and kept.

- `--ref` can be given several times. By convention the first one is the character sheet (identity, outfit, art style); the optional second one is an approved frame to edit.
- With `--edit`, the script runs in edit mode: composition, camera and lighting are taken from the second reference, and only what `--edit` describes is changed.
- Model and reasoning effort: environment variables `CODEX_MODEL` / `CODEX_EFFORT`, or `--model` / `--effort`.
- Codex executable: `codex` on `PATH`, or the `CODEX_EXE` environment variable. On Windows the Codex desktop app's bundled `codex.exe` is found automatically.
- Only an image from this run's own Codex session is accepted, so several runs can go in parallel safely.
- Each image takes about 1–3 minutes and uses your ChatGPT quota. The image model sometimes refuses close-ups such as "drawing a bow with an arrow on the string"; describing a state instead (e.g. "fingertips resting on the string, no arrow") usually works.

```powershell
python -I codex_image.py --ref character_sheet.png --prompt-file S10.txt --out stills/S10.png
python -I codex_image.py --ref sheet.png --ref stills/S10.png --edit "eyes now open" --prompt-file S10.txt --out stills/S10d.png
```

Requirements: Python 3.11+, Codex CLI or the Codex desktop app. License: MIT.
