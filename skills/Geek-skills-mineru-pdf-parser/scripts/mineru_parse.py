#!/usr/bin/env python3
"""用已安装的 MinerU 转换整份 PDF，逐份核实新产物。"""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile


ENV = dict(os.environ, MINERU_MODEL_SOURCE="local", MINERU_UPDATE_CHECK_ENABLED="false",
           HF_HUB_OFFLINE="1", NO_COLOR="1", COLUMNS="160")


def help_text(*cmd):
    if not shutil.which(cmd[0]):
        return ""
    result = subprocess.run([*cmd, "--help"], env=ENV, capture_output=True,
                            text=True, errors="replace", timeout=30)
    return result.stdout + result.stderr if result.returncode == 0 else ""


def has(help_output, flag):
    return re.search(r"(?<![\w-])" + re.escape(flag) + r"(?![\w-])", help_output)


def detect(args):
    if not (args.backend or args.lang):
        kit = help_text("mineru-kit", "parse")
        if has(kit, "--format") and has(kit, "-o") and "zip" in kit.lower():
            pages = ["--pages", "all"] if has(kit, "--pages") else []
            return "kit", [*pages, "--format", "zip"]
        if args.format == "markdown":
            library = help_text("mineru", "parse")
            if has(library, "--pages") and has(library, "-o"):
                return "library", ["--pages", "all"]

    legacy = help_text("mineru")
    if not (has(legacy, "-p") and has(legacy, "-o")):
        raise ValueError("未找到支持所需选项的 MinerU。请检查 mineru-kit parse --help "
                         "或 mineru --help。仅文档库模式时需指定 --format markdown。")
    flags = []
    if args.backend:
        names = [args.backend, args.backend + "-auto-engine"]
        backend = next((name for name in names if has(legacy, name)), None)
        if not has(legacy, "--backend") or not backend:
            raise ValueError("旧版帮助未列出所选后端")
        flags += ["--backend", backend]
    if args.lang:
        if not has(legacy, "--lang"):
            raise ValueError("旧版帮助未列出 --lang")
        flags += ["--lang", args.lang]
    return "legacy", flags


def page_count(pdf):
    if shutil.which("pdfinfo"):
        result = subprocess.run(["pdfinfo", str(pdf)], env=dict(ENV, LC_ALL="C"),
                                text=True, errors="replace", capture_output=True, timeout=30)
        match = re.search(r"^Pages:\s+(\d+)\s*$", result.stdout, re.M)
        if result.returncode == 0 and match:
            return int(match[1])
    try:
        import pypdfium2
        with pypdfium2.PdfDocument(str(pdf)) as document:
            return len(document)
    except (ImportError, RuntimeError, ValueError) as exc:
        raise ValueError("无法获取页数，请检查 PDF 及 pdfinfo 或 pypdfium2") from exc


def parse(pdf, work, mode, flags):
    if mode == "legacy":
        cmd = ["mineru", "-p", pdf, "-o", work]
    elif mode == "kit":
        archive = work / "result.zip"
        cmd = ["mineru-kit", "parse", pdf, "-o", archive]
    else:
        cmd = ["mineru", "parse", pdf, "-o", work / (pdf.stem + ".md")]
    subprocess.run([*cmd, *flags], env=ENV, check=True)
    if mode == "kit":
        with zipfile.ZipFile(archive) as bundle:
            for item in bundle.infolist():
                name = item.filename
                if ".." in Path(name).parts or name.startswith("/") or "\\" in name or ":" in name:
                    raise ValueError("压缩包内路径异常")
                bundle.extract(item, work)
        archive.unlink()


def require_file(work, pattern):
    files = [p for p in work.rglob(pattern) if p.is_file()]
    if len(files) != 1 or not files[0].read_text(encoding="utf-8").strip():
        raise ValueError(f"{pattern} 缺失、为空或匹配到多个文件")
    return files[0]


def verify(work, mode, fmt, count):
    paths = []
    if fmt != "json":
        paths.append(require_file(work, "*.md"))
    if mode != "library":
        if mode == "kit":
            metadata = require_file(work, "middle_json.json")
            content = require_file(work, "structured_content.json") if fmt != "markdown" else None
        else:
            metadata = require_file(work, "*_middle.json")
            content = require_file(work, "*_content_list.json") if fmt != "markdown" else None

        for file in (metadata, content):
            if not file:
                continue
            data = json.loads(file.read_text(encoding="utf-8"))
            if mode == "legacy" and file == content:
                if not isinstance(data, list) or not data:
                    raise ValueError("旧版内容列表为空或格式错误")
                continue
            key = "pages" if mode == "kit" else "pdf_info"
            pages = data.get(key) if isinstance(data, dict) else None
            if not isinstance(pages, list) or data.get("is_full_document") is False:
                raise ValueError(f"{file.name} 无完整页码记录")
            if len(pages) != count or any(
                not isinstance(p, dict) or type(p.get("page_idx")) is not int or p["page_idx"] != i
                for i, p in enumerate(pages)
            ):
                raise ValueError(f"{file.name} 页码不完整或错序，原件 {count} 页，得到 {len(pages)} 页")
            if mode == "kit" and file == content and not any(p.get("blocks") for p in pages):
                raise ValueError("所有页面的正文块都为空")
        if content:
            paths.append(content)
    return [p.relative_to(work) for p in paths]


def convert(pdf, output, mode, flags, fmt):
    target = output / pdf.stem
    if target.exists() or target.is_symlink():
        raise ValueError(f"目标已存在，拒绝覆盖 {target}")
    count = page_count(pdf)
    if count < 1:
        raise ValueError("PDF 没有可用页面")
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        work = Path(tmp)
        parse(pdf, work, mode, flags)
        paths = verify(work, mode, fmt, count)
        work.rename(target)
    status = "已请求全部页面，覆盖待核验" if mode == "library" else "页码已核对"
    print(f"{pdf.name}（原件 {count} 页，{status}）", *(target / p for p in paths))


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("input", type=Path)
    parser.add_argument("-o", "--output", type=Path, required=True, help="输出目录")
    parser.add_argument("--format", choices=["markdown", "json", "all"], default="all")
    parser.add_argument("--batch", action="store_true", help="逐份转换指定目录中的 PDF")
    parser.add_argument("--lang", help="旧版 OCR 语言")
    parser.add_argument("--backend", choices=["pipeline", "vlm", "hybrid",
                                             "vlm-auto-engine", "hybrid-auto-engine"],
                        help="旧版本地后端")
    args = parser.parse_args()
    try:
        source = args.input.resolve()
        candidates = source.iterdir() if args.batch else [source]
        files = sorted(p for p in candidates if p.is_file() and p.suffix.lower() == ".pdf")
        if not files:
            parser.error("未找到 PDF 文件，目录输入需要 --batch")
        mode, flags = detect(args)
        output = args.output.resolve()
        output.mkdir(parents=True, exist_ok=True)
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))

    failures = 0
    for pdf in files:
        try:
            convert(pdf, output, mode, flags, args.format)
        except (OSError, ValueError, RuntimeError, subprocess.SubprocessError,
                zipfile.BadZipFile) as exc:
            failures += 1
            print(f"失败 {pdf.name} | {exc}", file=sys.stderr)
    return int(failures > 0)


if __name__ == "__main__":
    sys.exit(main())
