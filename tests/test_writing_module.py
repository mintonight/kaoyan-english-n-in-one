#!/usr/bin/env python3
"""End-to-end Playwright tests for writing.html, index.html 4th card, and 24-line answer sheet unification.

Run:
  python tests/test_writing_module.py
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
    return httpd, f"http://{HOST}:{httpd.server_address[1]}"


def assert_true(cond, msg, failures):
    if cond:
        print(f"  OK  : {msg}")
    else:
        print(f"  FAIL: {msg}")
        failures.append(msg)


def run() -> int:
    httpd, base_url = start_server()
    failures: list[str] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            context = browser.new_context(
                viewport={"width": 1366, "height": 900},
                permissions=["clipboard-read", "clipboard-write"],
            )
            page = context.new_page()
            page_errors: list[str] = []
            console_errors: list[str] = []
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on(
                "console",
                lambda msg: console_errors.append(msg.text) if msg.type == "error" else None,
            )

            # 1. Home page has 4th card linking to writing.html
            page.goto(f"{base_url}/index.html", wait_until="domcontentloaded")
            wr_card = page.locator("a.card[href='writing.html']")
            assert_true(wr_card.is_visible(), "home page shows 4th card for writing.html", failures)
            wr_card.click()
            page.wait_for_selector("#writing-textarea")

            # 2. Verify 4 years and 24 mini-paper rows
            assert_true(page.locator("#year-strip .year-pill").count() == 4, "writing page renders 4 years (2022-2025)", failures)
            assert_true(page.locator("#mini-rows .mini-row").count() == 24, "mini paper visualizer has 24 rows", failures)
            assert_true(page.locator("#meter-lines").inner_text().strip() == "0/24", "initial occupied lines is 0/24", failures)

            # 3. Verify all 4 Part B charts load cleanly
            page.locator("#btn-part-b").click()
            for year in [2025, 2024, 2023, 2022]:
                page.locator(f"#year-strip .year-pill[data-year='{year}']").click()
                page.wait_for_selector("#prompt-chart-img")
                page.wait_for_timeout(80)
                ok = page.evaluate(
                    """() => {
                      const img = document.getElementById('prompt-chart-img');
                      return !!(img && img.complete && img.naturalWidth > 200);
                    }"""
                )
                assert_true(ok, f"{year} Part B chart screenshot loaded cleanly", failures)

            # 4. Write a Part B essay and check word count, line occupancy, mini paper, and AI prompt
            essay_b = (
                "The bar chart above presents statistics on the main types of daily recreational activities "
                "undertaken by senior citizens in a certain community. Among the five activities listed, "
                "watching TV ranks first at 90.8%, followed by taking a walk at 68.3%.\n\n"
                "Several factors account for this phenomenon. Firstly, as people age, declining physical strength "
                "leads many seniors to prefer relaxing indoor activities such as watching television. Meanwhile, "
                "growing awareness of health encourages them to take daily walks in nearby parks to keep fit.\n\n"
                "In conclusion, communities should offer more diverse and accessible leisure programs so that "
                "elderly residents can enjoy a healthier and more fulfilling later life."
            )
            page.locator("#year-strip .year-pill[data-year='2025']").click()
            page.locator("#btn-part-b").click()
            page.locator("#writing-textarea").fill(essay_b)
            page.wait_for_timeout(450)  # wait for debounced save + metrics

            words_val = int(page.locator("#meter-words").inner_text().strip())
            assert_true(100 < words_val < 160, f"word count measured accurately ({words_val})", failures)
            assert_true(page.locator("#meter-paras").inner_text().strip() == "3 段", "paragraph count is 3 段", failures)
            lit_rows = page.evaluate(
                """() => Array.from(document.querySelectorAll('#mini-rows .mini-row-ink'))
                  .filter(el => parseFloat(el.style.width) > 0).length"""
            )
            assert_true(lit_rows >= 6, f"mini paper lit up occupied lines ({lit_rows} rows)", failures)

            # Test handwriting size toggle reflow
            lines_md = page.locator("#meter-lines").inner_text().strip()
            page.locator("#size-seg button[data-size='lg']").click()
            page.wait_for_timeout(80)
            lines_lg = page.locator("#meter-lines").inner_text().strip()
            assert_true(int(lines_lg.split("/")[0]) >= int(lines_md.split("/")[0]), f"large font size increases/keeps line occupancy ({lines_md} -> {lines_lg})", failures)
            page.locator("#size-seg button[data-size='md']").click()
            page.wait_for_timeout(60)

            # Test AI grading prompt copy (Part B includes chart data + 15pt rubric)
            page.locator("#btn-copy-ai-grade").click()
            page.wait_for_timeout(80)
            copied_b = page.evaluate("() => navigator.clipboard.readText()")
            assert_true(
                "2025 年考研英语（二）Part B" in copied_b
                and "90.8%" in copied_b
                and "13–15 分（第五档）" in copied_b
                and "watching TV ranks first" in copied_b,
                "Part B AI grading prompt includes directions, chart summary, essay, and 15pt rubric",
                failures,
            )

            # Test overflow detection (> 24 lines)
            long_text = "\n".join([f"Line {i}: This is a sample sentence to test 24-line overflow." for i in range(1, 28)])
            page.locator("#writing-textarea").fill(long_text)
            page.wait_for_timeout(100)
            assert_true(
                "is-overflow" in (page.locator("#sheet-inner").get_attribute("class") or ""),
                "exceeding 24 lines triggers overflow styling on sheet",
                failures,
            )
            assert_true(page.locator("#mini-overflow-badge").is_visible(), "overflow badge visible on mini paper", failures)
            assert_true(page.locator("#meter-status").inner_text().strip() == "超出 24 行", "status pill reports 超出 24 行", failures)

            # Restore clean essay_b & wait for persistence
            page.locator("#writing-textarea").fill(essay_b)
            page.wait_for_timeout(450)

            # 5. Verify Part A AI grading prompt (10pt rubric) & reload persistence
            page.locator("#btn-part-a").click()
            essay_a = "Dear John,\n\nI am writing to invite you to join our short play adapted from Journey to the West.\n\nBest regards,\nLi Ming"
            page.locator("#writing-textarea").fill(essay_a)
            page.wait_for_timeout(450)
            page.locator("#btn-copy-ai-grade").click()
            page.wait_for_timeout(80)
            copied_a = page.evaluate("() => navigator.clipboard.readText()")
            assert_true(
                "2025 年考研英语（二）Part A" in copied_a and "9–10 分（第五档）" in copied_a and "Dear John" in copied_a,
                "Part A AI grading prompt includes directions, essay, and 10pt rubric",
                failures,
            )

            # 6. Verify Home page reflects saved writing progress (2 / 8)
            page.goto(f"{base_url}/index.html", wait_until="domcontentloaded")
            prog_text = page.locator("#idx-prog-writing").inner_text()
            assert_true("2" in prog_text and "8" in prog_text, f"home card shows writing progress ({prog_text})", failures)

            # 7. Verify spelling.html unified to 24 lines & links to writing.html
            page.goto(f"{base_url}/spelling.html", wait_until="domcontentloaded")
            assert_true(page.locator("a[href='writing.html']").is_visible(), "spelling topnav links to writing.html", failures)
            page.locator(".dcard").first.click()
            page.wait_for_selector("#sheetLines")
            spelling_rows = page.evaluate(
                """() => {
                  const el = document.getElementById('sheetLines');
                  const cs = getComputedStyle(el);
                  const mh = parseFloat(cs.minHeight);
                  const lh = parseFloat(cs.lineHeight);
                  return Math.round(mh / lh);
                }"""
            )
            assert_true(spelling_rows == 24, f"spelling.html answer sheet unified to 24 lines (got {spelling_rows})", failures)

            assert_true(len(page_errors) == 0, f"no page errors ({page_errors})", failures)
            assert_true(len(console_errors) == 0, f"no console errors ({console_errors})", failures)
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
    print("All writing module E2E tests passed.")
    return 0


if __name__ == "__main__":
    os.chdir(ROOT)
    sys.exit(run())
