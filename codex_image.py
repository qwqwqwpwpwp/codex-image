"""Generate one image with the Codex CLI (`codex exec`) and save it to a path. If an image already exists there, it is renamed with a suffix such as _v1 or _v2.

    python -I codex_image.py --ref character_sheet.png --prompt-file S10.txt --out stills/S10.png
    python -I codex_image.py --ref sheet.png --ref stills/S10.png --edit "eyes now open" --prompt-file S10.txt --out stills/S10d.png

- --ref can be given several times: the 1st is by convention the character sheet (identity, outfit, art style); the optional 2nd is an approved frame to edit.
- With --edit the script runs in edit mode: composition, camera position and lighting come from the 2nd reference; only the change specified by --edit is made.
- Model and reasoning effort: env vars CODEX_MODEL / CODEX_EFFORT, or --model / --effort.
- Codex executable: `codex` on PATH, or the CODEX_EXE env var.
- About 1-3 minutes per image; uses your ChatGPT quota. The image model sometimes refuses close-ups like "drawing a bow with an arrow on the string"; describe a state instead, e.g. "fingertips resting on the string, no arrow".
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

GEN = Path.home() / ".codex" / "generated_images"

PREFIX = (
    "Generate exactly ONE image with your image generation tool. Do not run commands and do not write files. "
    "Image 1 is the character sheet: use it for the character's identity, face, hair, ornaments, outfit and props, "
    "and for the art style. Do not copy the sheet's layout, background or pose; follow the prompt for composition. "
    "Landscape 16:9.\n\nPrompt:\n"
)
PLAIN_PREFIX = (
    "Generate exactly ONE image with your image generation tool. Do not run commands and do not write files. "
    "Landscape 16:9.\n\nPrompt:\n"
)
EDIT_PREFIX = (
    "Generate exactly ONE image with your image generation tool. Do not run commands and do not write files. "
    "Image 1 is the character sheet: use it for the character's identity, outfit and art style. "
    "Landscape 16:9.\n\n"
    "Image 2 is the approved frame of this shot. Keep exactly the same composition, camera angle, framing, "
    "background, lighting, colors, outfit and hair ornament; change ONLY the following:\n"
)


def find_codex():
    exe = os.environ.get("CODEX_EXE") or shutil.which("codex")
    if exe:
        return exe
    if sys.platform == "win32":
        # The Codex desktop app (Microsoft Store) bundles codex.exe; its install path contains the version, so look it up each time
        loc = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", "(Get-AppxPackage OpenAI.Codex).InstallLocation"],
            capture_output=True, text=True,
        ).stdout.strip()
        cand = Path(loc) / "app" / "resources" / "codex.exe" if loc else None
        if cand and cand.exists():
            return str(cand)
    sys.exit("codex not found: install the Codex CLI or set the CODEX_EXE env var")


def backup_name(dst):
    n = 1
    while dst.with_name(f"{dst.stem}_v{n}{dst.suffix}").exists():
        n += 1
    return dst.with_name(f"{dst.stem}_v{n}{dst.suffix}")


def publish(img, dst):
    """Copy the new image to a temp file in the destination folder, rename the old image with a _vN suffix, and replace the destination atomically. The old image is preserved if publishing fails partway through."""
    tmp = dst.with_name(f".{dst.stem}.{os.getpid()}.tmp{dst.suffix}")
    shutil.copy2(img, tmp)
    try:
        if dst.exists():
            os.link(dst, backup_name(dst)) if hasattr(os, "link") else shutil.copy2(dst, backup_name(dst))
        os.replace(tmp, dst)
    finally:
        if tmp.exists():
            tmp.unlink()


def run_codex(prompt, refs, workdir, log, model=None, effort=None):
    cmd = [find_codex(), "exec", "--skip-git-repo-check", "--ephemeral", "--color", "never",
           "-C", str(workdir), "-s", "read-only"]
    if model:
        cmd += ["-m", model]
    if effort:
        cmd += ["-c", f'model_reasoning_effort="{effort}"']
    for r in refs:
        cmd += ["-i", str(r)]
    with log.open("w", encoding="utf-8") as fh:
        # Pass the prompt through stdin: -i accepts multiple files and would treat a following positional argument as an image path
        rc = subprocess.run(cmd, input=prompt.encode("utf-8"), stdout=fh, stderr=subprocess.STDOUT,
                            timeout=1800).returncode
    if rc != 0:
        return None
    # The session ID in the log names the subfolder under generated_images, so each run picks up only its own output
    m = re.search(r"session id: ([0-9a-f-]+)", log.read_text(encoding="utf-8", errors="replace"))
    if not m:
        return None
    pngs = sorted((GEN / m[1]).glob("*.png"), key=lambda p: p.stat().st_mtime)
    return pngs[-1] if pngs else None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Generate one image with codex exec")
    ap.add_argument("--ref", action="append", default=[], help="reference image, repeatable; the 1st is the character sheet")
    src = ap.add_mutually_exclusive_group()
    src.add_argument("--prompt-file", help="prompt file (UTF-8)")
    src.add_argument("--prompt", help="prompt text")
    ap.add_argument("--edit", help="edit mode: change only what is described here (needs a 2nd --ref)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--model", default=os.environ.get("CODEX_MODEL"))
    ap.add_argument("--effort", default=os.environ.get("CODEX_EFFORT"),
                    choices=[None, "minimal", "low", "medium", "high", "xhigh"])
    a = ap.parse_args()

    text = Path(a.prompt_file).read_text(encoding="utf-8") if a.prompt_file else (a.prompt or "")
    if not text and not a.edit:
        sys.exit("Specify --prompt or --prompt-file.")
    for r in a.ref:
        if not Path(r).is_file():
            sys.exit(f"reference image not found: {r}")
    if a.edit:
        if len(a.ref) < 2:
            sys.exit("--edit requires at least two --ref arguments: the character sheet first, then the frame to edit.")
        prompt = EDIT_PREFIX + a.edit
        if text:
            prompt += "\n\nFor reference, the new frame should match this description:\n" + text
    elif a.ref:
        prompt = PREFIX + text
    else:
        prompt = PLAIN_PREFIX + text

    dst = Path(a.out)
    dst.parent.mkdir(parents=True, exist_ok=True)
    log = dst.with_name(f".{dst.stem}.{os.getpid()}.log")
    img = run_codex(prompt, a.ref, dst.parent, log, a.model, a.effort)
    if img is None:
        sys.exit(f"No image was generated, or none could be verified as output from this run. See the log at {log}")
    publish(img, dst)
    print(f"saved {dst} (from {img})")


if __name__ == "__main__":
    main()
