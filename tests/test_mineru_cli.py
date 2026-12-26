"""离线回归测试。运行 python3 -B tests/test_mineru_cli.py，无需安装 MinerU。"""

import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (Path(__file__).resolve().parents[1] / "skills" / "Geek-skills-mineru-pdf-parser"
          / "scripts" / "mineru_parse.py")

FAKE = r'''
import json, os, sys, zipfile
from pathlib import Path

assert os.environ["MINERU_MODEL_SOURCE"] == "local"
args = sys.argv[1:]
mode = os.environ["MODE"]
if "--help" in args:
    print({"kit": "--format markdown|middle_json|zip --pages -o",
           "legacy": "-p --path -o --output --backend pipeline|vlm-auto-engine --lang",
           "library": "--pages -o"}[mode])
    sys.exit(0)
pdf = Path(args[1])
out = Path(args[args.index("-o")+1])
if mode != "legacy":
    assert args[0] == "parse" and args[args.index("--pages")+1] == "all"
if pdf.stem == "error":
    sys.exit(8)
if pdf.stem == "missing":
    sys.exit(0)
pages = [{"page_idx": i, "blocks": [{"type": "text"}]} for i in range(11)]
if pdf.stem == "blank":
    for page in pages:
        page["blocks"] = []
if pdf.stem == "short":
    pages.pop()
if pdf.stem == "duplicate":
    pages[-1]["page_idx"] = 9
data = json.dumps({"pages": pages, "is_full_document": True})
if mode == "kit":
    assert args[args.index("--format")+1] == "zip"
    with zipfile.ZipFile(out,"w") as z:
        z.writestr("markdown.md", " " if pdf.stem == "empty" else "page 11")
        z.writestr("middle_json.json", data)
        z.writestr("structured_content.json", "{" if pdf.stem == "bad" else data)
        z.writestr("images/page_0.png", b"asset")
        if pdf.stem == "unsafe":
            z.writestr("../escaped", "bad")
elif mode == "legacy":
    assert args[0] == "-p" and "vlm-auto-engine" in args and "ch" in args
    out = out / "auto"
    out.mkdir()
    (out / "a.md").write_text("page 11")
    (out / "a_middle.json").write_text(json.dumps({"pdf_info": pages}))
    (out / "a_content_list.json").write_text('[{"type":"text"}]')
else:
    out.write_text("page 11")
'''


@unittest.skipIf(os.name == "nt", "使用 POSIX 可执行文件替身")
class MineruTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.out = self.root / "results"
        self.pdf = self.root / "报告 11.PDF"
        self.pdf.touch()
        self.stub("pdfinfo", 'print("Pages: 11")')

    def stub(self, name, source):
        path = self.root / name
        path.write_text(f"#!{sys.executable}\n" + source, encoding="utf-8")
        path.chmod(0o755)

    def invoke(self, *args, mode="kit", source=None):
        if mode:
            self.stub("mineru-kit" if mode == "kit" else "mineru", FAKE)
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), str(source or self.pdf), "-o", str(self.out), *args],
            capture_output=True, text=True, env=dict(os.environ, PATH=str(self.root), MODE=mode)
        )

    def test_kit_whole_pdf_and_existing_output(self):
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("11 页，页码已核对", result.stdout)
        target = self.out / self.pdf.stem
        self.assertEqual((target / "images/page_0.png").read_bytes(), b"asset")
        (target / "markdown.md").write_text("keep")
        self.assertNotEqual(self.invoke().returncode, 0)
        self.assertEqual((target / "markdown.md").read_text(), "keep")

    def test_batch_rejects_partial_empty_invalid_missing_and_failed(self):
        for name in ["short", "duplicate", "empty", "bad", "missing", "error", "unsafe"]:
            (self.root / (name + ".pdf")).touch()
        result = self.invoke("--batch", source=self.root)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stderr.count("失败 "), 7, result.stderr)
        self.assertIn("原件 11 页，得到 10 页", result.stderr)
        self.assertEqual(list(self.out.iterdir()), [self.out / self.pdf.stem])

    def test_json_only_rejects_no_content(self):
        blank = self.root / "blank.pdf"
        blank.touch()
        result = self.invoke("--format", "json", source=blank)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("正文块都为空", result.stderr)
        result = self.invoke("--format", "json")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("structured_content.json", result.stdout)

    def test_legacy(self):
        result = self.invoke("--backend", "vlm", "--lang", "ch", mode="legacy")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("a_content_list.json", result.stdout)

    def test_markdown_export_cannot_establish_page_coverage(self):
        result = self.invoke("--format", "markdown", mode="library")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("覆盖待核验", result.stdout)
        self.assertNotEqual(self.invoke(mode="library").returncode, 0)

    def test_missing_cli_refuses_install_and_empty_batch(self):
        self.assertNotEqual(self.invoke(mode="").returncode, 0)
        self.assertNotEqual(self.invoke("--install", mode="").returncode, 0)
        self.pdf.unlink()
        self.assertNotEqual(self.invoke("--batch", source=self.root).returncode, 0)
        self.assertFalse(self.out.exists())


if __name__ == "__main__":
    unittest.main()
