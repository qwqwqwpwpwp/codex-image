<p align="right"><a href="README.md">English</a> | <b>简体中文</b></p>

# codex-image

用 Codex 命令行（codex exec）的生图功能出一张图，存到指定路径；已有同名图时旧图改名 _v1、_v2… 保留。

- --ref 可以给多张：第 1 张约定是角色设定图（身份、服装、画风），第 2 张（可选）是要在上面局部修改的定稿。
- --edit 给出时走「局部修改」模式：构图、机位、光线沿用第 2 张，只改 edit 里写的那一点。
- 模型和思考强度：环境变量 CODEX_MODEL / CODEX_EFFORT，或 --model / --effort。
- codex 可执行文件：PATH 里的 codex，或环境变量 CODEX_EXE。
- 每张约 1–3 分钟，消耗 ChatGPT 额度。生图模型偶尔会拒绝「拉弓、箭搭在弦上」这类特写，换成「指尖搭在弦上、没有箭」之类的状态描述即可。

```powershell
python -I codex_image.py --ref character_sheet.png --prompt-file S10.txt --out stills/S10.png
python -I codex_image.py --ref sheet.png --ref stills/S10.png --edit "eyes now open" --prompt-file S10.txt --out stills/S10d.png
```

依赖：Python 3.11+、Codex CLI 或 Codex 桌面版。许可：MIT。
