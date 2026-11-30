"""Record the notebook-fix gallery clip: the JupyterLab sidebar fixing a failing cell.

Flow: returns.ipynb is open. The analyst runs the load cell and the return-rate cell,
which fails with a TypeError. They ask the agent why; it reads the saved traceback
(read_cell_outputs), looks at the CSV, and proposes a change to the load cell, which
waits for approval in the sidebar. After Approve, the agent reruns the cells and
explains the fix. End on the notebook's fixed output.

    OPENROUTER_API_KEY=... python demos/gallery/record_notebook_fix.py
    # writes docs/assets/gallery/notebook-fix.{webm,png}

Set GALLERY_SHOTS=<dir> to also save a screenshot at each step for review.
"""
from __future__ import annotations

import json
import os
import tempfile
from importlib import metadata
from pathlib import Path

from playwright.sync_api import sync_playwright

from _gallery import GALLERY, VIEWPORT, Clock, encode, free_port, record_versions, seed, start, stop, wait_http, which

STEM = "notebook-fix"
FAST = float(os.environ.get("GALLERY_FAST", "3"))  # speed while waiting on the model
TYPE_DELAY_MS = 40
MODEL_TIMEOUT_MS = 300_000
SHOTS = Path(os.environ["GALLERY_SHOTS"]) if os.environ.get("GALLERY_SHOTS") else None
PROMPT = "The return-rate cell fails. Can you find out why and fix it?"


def shot(page, name: str) -> None:
    if SHOTS:
        SHOTS.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(SHOTS / f"{STEM}-{name}.png"))


def lab_settings(root: Path) -> Path:
    """A throwaway JupyterLab settings dir: no news toast, no restored layout."""
    settings = root / "lab-settings"
    notif = settings / "@jupyterlab" / "apputils-extension"
    notif.mkdir(parents=True)
    (notif / "notification.jupyterlab-settings").write_text(
        json.dumps({"fetchNews": "false", "checkForUpdates": False}), encoding="utf-8")
    return settings


def main() -> None:
    port = free_port()
    approvals = 0
    with tempfile.TemporaryDirectory(prefix="langstage-gallery-") as tmp:
        tmp_path = Path(tmp)
        ws = seed(STEM, tmp_path / "workspace")
        server = start(
            [which("langstage-jupyter"), "-a", f"{GALLERY / STEM / 'agent.py'}:graph", "--no-browser",
             "--port", str(port), "--IdentityProvider.token=", f"--ServerApp.root_dir={ws}"],
            log=tmp_path / "jupyter.log",
            cwd=ws,
            env={
                "JUPYTERLAB_SETTINGS_DIR": str(lab_settings(tmp_path)),
                "JUPYTERLAB_WORKSPACES_DIR": str(tmp_path / "lab-workspaces"),
            },
        )
        url = f"http://localhost:{port}"
        try:
            wait_http(f"{url}/api/status", timeout=180)
            with sync_playwright() as p:
                browser = p.chromium.launch()
                ctx = browser.new_context(viewport=VIEWPORT, record_video_dir=str(tmp_path / "video"),
                                          record_video_size=VIEWPORT)
                clock = Clock()
                page = ctx.new_page()
                page.goto(f"{url}/lab/tree/returns.ipynb?reset")
                page.locator(".jp-Notebook .jp-Cell").first.wait_for(timeout=60_000)
                page.locator("li[data-id='filebrowser']").click()
                page.locator("li[data-id='deepagents-chat']").click()
                chat = page.locator("#deepagents-chat")
                box = chat.locator("textarea").first
                box.wait_for()
                right = page.locator("#jp-right-stack").bounding_box()
                if right:  # widen the sidebar so replies wrap less
                    x, y = right["x"] - 2, VIEWPORT["height"] / 2
                    page.mouse.move(x, y)
                    page.mouse.down()
                    page.mouse.move(x - 170, y, steps=5)
                    page.mouse.up()
                page.wait_for_timeout(8000)
                shot(page, "0-loaded")
                page.wait_for_function(
                    "() => /Idle/.test(document.querySelector('#jp-main-statusbar')?.innerText || '')", timeout=90_000)
                chat.locator(".deepagents-chat-title").get_by_text("Wren").wait_for(timeout=90_000)
                page.wait_for_timeout(800)
                start_at = clock.now()
                segments: list[tuple[float, float | None, float]] = []

                # The analyst runs the load cell, then the return-rate cell, which fails.
                page.locator(".jp-Notebook .jp-CodeCell").first.click()
                page.keyboard.press("Shift+Enter")
                page.locator(".jp-OutputArea-output").get_by_text("Ridgeline", exact=False).first.wait_for(timeout=60_000)
                page.wait_for_timeout(1500)
                page.keyboard.press("Shift+Enter")
                page.locator(".jp-OutputArea-output").get_by_text("TypeError", exact=False).first.wait_for(timeout=30_000)
                page.wait_for_timeout(2500)
                shot(page, "1-error")

                box.click()
                box.press_sequentially(PROMPT, delay=TYPE_DELAY_MS)
                page.wait_for_timeout(400)
                box.press("Enter")
                fast_from = clock.now()
                segments.append((start_at, fast_from, 1))

                # Wait on the model; play each approval card at real speed.
                while True:
                    page.wait_for_timeout(1500)
                    approve = chat.locator("button:not([disabled])", has_text="Approve")
                    send = chat.locator(".deepagents-send-button")
                    page.wait_for_function(
                        """() => {
                            const c = document.querySelector('#deepagents-chat');
                            const btn = [...c.querySelectorAll('button')].some(b => b.textContent.trim() === 'Approve' && !b.disabled);
                            return btn || !!c.querySelector('.deepagents-send-button');
                        }""", timeout=MODEL_TIMEOUT_MS)
                    if approve.count():
                        page.wait_for_timeout(600)
                        card_at = clock.now()
                        segments.append((fast_from, card_at, FAST))
                        approve.last.scroll_into_view_if_needed()
                        page.wait_for_timeout(5500)
                        approvals += 1
                        shot(page, f"2-approval-{approvals}")
                        approve.last.click()
                        fast_from = clock.now()
                        segments.append((card_at, fast_from, 1))
                        continue
                    if send.count():
                        break

                done_at = clock.now()
                segments.append((fast_from, done_at, FAST))
                page.wait_for_timeout(1500)
                shot(page, "3-answer")
                # Show the fixed table and the overall rate in the notebook.
                last = page.locator(".jp-Notebook .jp-CodeCell").last
                last.scroll_into_view_if_needed()
                page.wait_for_timeout(5000)
                shot(page, "4-notebook")
                segments.append((done_at, None, 1))

                video = page.video
                ctx.close()
                browser.close()
                raw = Path(video.path())
        finally:
            stop(server)
        print("segments:", [(round(a, 1), b and round(b, 1), s) for a, b, s in segments])
        encode(raw, STEM, segments)
        record_versions(STEM, segments, extra={"approvals": approvals,
                                               "pandas": metadata.version("pandas")})


if __name__ == "__main__":
    main()
