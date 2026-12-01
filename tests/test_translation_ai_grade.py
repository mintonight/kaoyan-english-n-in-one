#!/usr/bin/env python3
"""Behavioral tests for one-click AI grading prompt copy on translation.html.

Run from the repo root or this directory:
  python tests/test_translation_ai_grade.py
"""
from __future__ import annotations

import http.server
import os
import sys
import threading
from functools import partial
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
HOST = "127.0.0.1"


def start_server():
    handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    httpd = http.server.ThreadingHTTPServer((HOST, 0), handler)
    httpd.daemon_threads = True
    t = threading.Thread(target=httpd.serve_forever, daemon=True)
    t.start()
    return httpd, f"http://{HOST}:{httpd.server_address[1]}/translation.html"


def assert_true(cond, msg, failures):
    if cond:
        print(f"  OK  : {msg}")
    else:
        print(f"  FAIL: {msg}")
        failures.append(msg)


def run():
    httpd, url = start_server()
    failures: list[str] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            context = browser.new_context(
                viewport={"width": 1280, "height": 900},
                permissions=["clipboard-read", "clipboard-write"],
            )
            page = context.new_page()
            page_errors: list[str] = []
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_selector("#btn-copy-ai-grade")

            # 1. Empty draft guard
            page.locator("#btn-copy-ai-grade").click()
            panel = page.locator("#ai-grade-panel")
            assert_true(panel.is_visible(), "empty draft shows warning panel", failures)
            assert_true("is-warn" in (panel.get_attribute("class") or ""), "empty draft panel has is-warn", failures)
            assert_true(page.locator("#ai-grade-pre").is_hidden(), "empty draft keeps prompt pre hidden", failures)

            # 2. Typing clears warning and builds prompt on copy
            sample_answer = "穿戴衣物对心理的影响指的是我们所穿的衣服如何影响我们的思想、情感和行为。"
            page.locator("#draft-textarea").fill(sample_answer)
            assert_true(panel.is_hidden(), "typing in draft hides stale panel", failures)

            page.locator("#btn-copy-ai-grade").click()
            page.wait_for_timeout(80)
            assert_true(panel.is_visible(), "copy shows confirmation panel", failures)
            assert_true("is-ok" in (panel.get_attribute("class") or ""), "copy panel has is-ok", failures)
            assert_true("copied" in (page.locator("#btn-copy-ai-grade").get_attribute("class") or ""), "button gets copied state", failures)

            copied = page.evaluate("() => navigator.clipboard.readText()")
            assert_true("2026 年考研英语（二）" in copied, "prompt includes exam year", failures)
            assert_true("The influence of wearables on psychology" in copied, "prompt includes English source", failures)
            assert_true(sample_answer in copied, "prompt includes user's translation", failures)
            assert_true("13–15 分（第一档）" in copied and "0–6 分（第四/五档）" in copied, "prompt includes scoring bands", failures)
            assert_true("核心评分细则" in copied, "prompt includes rubric criteria", failures)

            # 3. Toggle preview works and matches clipboard
            toggle = page.locator("#btn-toggle-ai-prompt")
            assert_true(toggle.is_visible(), "toggle preview button is visible", failures)
            toggle.click()
            pre = page.locator("#ai-grade-pre")
            assert_true(pre.is_visible(), "toggle opens prompt preview", failures)
            assert_true(pre.text_content() == copied.replace("\r\n", "\n"), "preview text matches copied prompt", failures)
            toggle.click()
            assert_true(pre.is_hidden(), "second toggle hides prompt preview", failures)

            # 4. Switching year clears feedback and uses new year's source
            years = page.locator("#year-strip .year-pill")
            years.nth(1).click()
            page.wait_for_timeout(60)
            assert_true(panel.is_hidden(), "switching year hides previous ai-grade panel", failures)
            yr2_answer = "这是 2025 年测试译文。"
            page.locator("#draft-textarea").fill(yr2_answer)
            page.locator("#btn-copy-ai-grade").click()
            page.wait_for_timeout(80)
            copied2 = page.evaluate("() => navigator.clipboard.readText()")
            assert_true("2025 年考研英语（二）" in copied2 and yr2_answer in copied2, "second year prompt uses new year and draft", failures)

            # 5. Clipboard failure fallback expands prompt automatically
            page.evaluate("""() => {
              Object.defineProperty(navigator, 'clipboard', {
                configurable: true,
                value: { writeText: () => Promise.reject(new Error('blocked')) }
              });
              document.execCommand = () => false;
            }""")
            page.locator("#btn-copy-ai-grade").click()
            page.wait_for_timeout(80)
            assert_true("is-warn" in (panel.get_attribute("class") or ""), "clipboard fallback shows warn banner", failures)
            assert_true(pre.is_visible(), "clipboard fallback auto-expands prompt preview", failures)

            assert_true(len(page_errors) == 0, f"no uncaught page errors ({page_errors})", failures)
            context.close()
            browser.close()
    finally:
        httpd.shutdown()

    print()
    if failures:
        print(f"{len(failures)} failure(s)")
        for f in failures:
            print(" -", f)
        return 1
    print("All translation AI-grade tests passed.")
    return 0


if __name__ == "__main__":
    os.chdir(ROOT)
    sys.exit(run())
