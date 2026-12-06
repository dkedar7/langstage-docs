"""Record the invoice-rounding gallery clip: the VS Code panel fixing a failing test.

Flow: a small invoicing repository has one failing test. The developer asks the agent in
the LangStage panel why; it runs the tests, reads the test and the code, and proposes an
edit, which waits for Approve in the panel. After Approve, it reruns the tests and says
what it changed.

The panel is recorded in langstage-vscode's webview harness: the real panel bundle and
host logic against the real sidecar, as the extension's own panel demo is, not a full
editor window. It needs a langstage-vscode checkout with the extension compiled
(``cd extension && npm ci && npm run compile``) and a Python with langstage-vscode,
pytest and the model package installed:

    VSCODE_REPO_DIR=../langstage-vscode LANGSTAGE_PYTHON=<python> \\
      OPENROUTER_API_KEY=... python demos/gallery/record_invoice_rounding.py
    # writes docs/assets/gallery/invoice-rounding.{webm,png}

Set GALLERY_SHOTS=<dir> to also save a screenshot at each step for review.
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from _gallery import GALLERY, encode, record_versions

STEM = "invoice-rounding"
HERE = Path(__file__).resolve().parent


def main() -> None:
    ext = Path(os.environ.get("VSCODE_REPO_DIR", "../langstage-vscode")).resolve() / "extension"
    if not (ext / "dist" / "panel" / "panelSession.js").exists():
        raise SystemExit(f"compile the extension first: cd {ext} && npm ci && npm run compile")
    python = os.environ.get("LANGSTAGE_PYTHON", "python")
    version = subprocess.run(
        [python, "-c", "import importlib.metadata as m; print(m.version('langstage-vscode'), m.version('langstage-core'))"],
        capture_output=True, text=True, check=True,
    ).stdout.split()
    with tempfile.TemporaryDirectory(prefix="lsg-") as tmp:
        tmp_path = Path(tmp)
        example = tmp_path / STEM
        shutil.copytree(GALLERY / STEM, example, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
        out = tmp_path / "out"
        out.mkdir()
        spec = ext / "test" / "record" / "gallery-invoice-rounding.ts"
        shutil.copy(HERE / "record_invoice_rounding.spec.ts", spec)
        config = ext / "test" / "record" / "gallery.config.ts"
        config.write_text(
            "import { defineConfig } from '@playwright/test';\n"
            "export default defineConfig({ testDir: '.', testMatch: /gallery-invoice-rounding\\.ts$/, workers: 1,\n"
            "  outputDir: '../../test-results/gallery', reporter: 'list', use: { browserName: 'chromium' } });\n",
            encoding="utf-8",
        )
        env = {**os.environ, "GALLERY_VSCODE_EXT": str(ext), "GALLERY_WORKSPACE": str(example / "workspace"),
               "GALLERY_OUT": str(out), "LANGSTAGE_PYTHON": python}
        try:
            subprocess.run(["npx", "playwright", "test", "-c", str(config)], cwd=ext, env=env, check=True,
                           shell=os.name == "nt")
        finally:
            spec.unlink(missing_ok=True)
            config.unlink(missing_ok=True)
        timings = json.loads((out / "timings.json").read_text(encoding="utf-8"))
        segments = [tuple(s) for s in timings["segments"]]
        print("segments:", [(round(a, 1), b and round(b, 1), s) for a, b, s in segments])
        print("frames:", sorted(set(timings["frames"])))
        encode(Path(timings["video"]), STEM, segments, width=560)
        record_versions(STEM, segments, extra={"approvals": timings["approvals"]},
                        packages={"langstage-vscode": version[0], "langstage-core": version[1]})


if __name__ == "__main__":
    main()
