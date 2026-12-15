#!/usr/bin/env python3
"""End-to-end Playwright tests for spelling.html finish confirmation modal.

Run:
  python tests/test_spelling_finish_modal.py
"""
from __future__ import annotations

import http.server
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


def fill_current_sentence_correctly(page):
    """Fill every word input on the active sentence with its exact expected word."""
    page.evaluate(
        """() => {
          const list = Array.from(document.querySelectorAll('#sheetActiveSentence .winput, #sentenceClassic .winput'));
          const setName = document.getElementById('crumbText').textContent.split(' / ')[1];
          const set = (window.SPELLING_DATA.SETS || []).find(s => s.name === setName);
          const metaText = document.getElementById('metaRight').textContent;
          const m = /第\\s*(\\d+)\\s*\\//.exec(metaText);
          const pos = m ? parseInt(m[1], 10) - 1 : 0;
          const en = set.items[pos].en;
          const words = [];
          let i = 0;
          while (i < en.length) {
            const wm = /^[A-Za-z0-9]+(?:['’\\-][A-Za-z0-9]+)*(?:\\.[0-9]+)?%?/.exec(en.slice(i));
            if (wm) { words.push(wm[0]); i += wm[0].length; } else { i++; }
          }
          list.forEach((inp, idx) => {
            inp.value = words[idx] || '';
            inp.dispatchEvent(new Event('input', { bubbles: true }));
          });
        }"""
    )


def run() -> int:
    httpd, base_url = start_server()
    failures: list[str] = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True)
            context = browser.new_context(viewport={"width": 1366, "height": 900})
            page = context.new_page()
            page_errors: list[str] = []
            console_errors: list[str] = []
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            page.on(
                "console",
                lambda msg: console_errors.append(msg.text) if msg.type == "error" else None,
            )

            page.goto(f"{base_url}/spelling.html", wait_until="domcontentloaded")
            page.wait_for_selector(".dcard[data-id='s2026']")

            # 1. Enter first essay (s2026: 9 sentences) and spell every sentence
            page.locator(".dcard[data-id='s2026']").click()
            page.wait_for_selector("#sheetActiveSentence")
            for idx in range(9):
                fill_current_sentence_correctly(page)
                if idx < 8:
                    page.locator("#btnNext").click()
                    page.wait_for_timeout(30)

            assert_true(
                "2026 范文" in page.locator("#crumbText").inner_text(),
                "still on 2026 范文 at sentence 9",
                failures,
            )
            assert_true(
                page.locator("#btnNext").inner_text().strip() == "下一篇",
                "last sentence bottom button shows 下一篇",
                failures,
            )
            assert_true(
                page.locator("#btnFloatNext").inner_text().strip() == "下一篇",
                "last sentence floating button shows 下一篇",
                failures,
            )

            # 2. Clicking #btnNext at end of completed essay opens confirmation modal instead of jumping
            page.locator("#btnNext").click()
            page.wait_for_timeout(40)
            assert_true(
                page.locator("#setFinishModal").is_visible(),
                "clicking #btnNext on last sentence opens confirmation modal",
                failures,
            )
            assert_true(
                "2026 范文" in page.locator("#crumbText").inner_text(),
                "article does NOT switch before confirmation",
                failures,
            )
            assert_true(
                "本篇文章已拼写完成" in page.locator("#setFinishHeading").inner_text(),
                "completed essay modal heading celebrates completion",
                failures,
            )
            summary_text = page.locator("#setFinishSummary").inner_text()
            assert_true(
                "2026 范文" in summary_text and "9 / 9 句" in summary_text and "2026 考试样题" in summary_text,
                f"summary shows current progress and next essay ({summary_text!r})",
                failures,
            )

            # 3. Clicking stay closes modal and keeps user on current article
            page.locator("#btnFinishStay").click()
            page.wait_for_timeout(40)
            assert_true(
                not page.locator("#setFinishModal").is_visible(),
                "clicking 留在本篇 closes modal",
                failures,
            )
            assert_true(
                "2026 范文" in page.locator("#crumbText").inner_text(),
                "stays on 2026 范文 after clicking 留在本篇",
                failures,
            )

            # 4. Trigger via floating button and dismiss via Escape
            page.locator("#btnFloatNext").click()
            page.wait_for_timeout(40)
            assert_true(
                page.locator("#setFinishModal").is_visible(),
                "clicking #btnFloatNext opens confirmation modal",
                failures,
            )
            page.keyboard.press("Escape")
            page.wait_for_timeout(40)
            assert_true(
                not page.locator("#setFinishModal").is_visible(),
                "pressing Escape closes confirmation modal",
                failures,
            )

            # 5. Trigger via keyboard shortcut Alt+ArrowRight, verify repeat does not auto-confirm, then confirm
            page.keyboard.press("Alt+ArrowRight")
            page.wait_for_timeout(40)
            assert_true(
                page.locator("#setFinishModal").is_visible(),
                "Alt+ArrowRight on last sentence opens confirmation modal",
                failures,
            )
            page.keyboard.press("Alt+ArrowRight")
            page.wait_for_timeout(40)
            assert_true(
                page.locator("#setFinishModal").is_visible() and "2026 范文" in page.locator("#crumbText").inner_text(),
                "repeated Alt+ArrowRight while modal open does not auto-jump",
                failures,
            )
            page.locator("#btnFinishNext").click()
            page.wait_for_timeout(60)
            assert_true(
                not page.locator("#setFinishModal").is_visible(),
                "clicking 进入下一篇 closes modal",
                failures,
            )
            assert_true(
                "2026 考试样题" in page.locator("#crumbText").inner_text()
                and "第 1 / 9 项" in page.locator("#metaRight").inner_text(),
                "confirmed modal transitions to next essay at sentence 1",
                failures,
            )

            # 6. Switch to card mode, skip to last sentence without completing all sentences, verify modal & return home
            page.locator(".mode-btn[data-mode='card']").click()
            page.wait_for_timeout(30)
            for _ in range(8):
                page.locator("#btnNext").click()
                page.wait_for_timeout(20)
            page.locator("#btnNext").click()
            page.wait_for_timeout(40)
            assert_true(
                page.locator("#setFinishModal").is_visible(),
                "card mode also shows confirmation modal on last sentence",
                failures,
            )
            assert_true(
                "已到本篇文章最后一句" in page.locator("#setFinishHeading").inner_text()
                and "未完成" in page.locator("#setFinishDesc").inner_text(),
                "incomplete essay modal warns about remaining unfinished sentences",
                failures,
            )
            page.locator("#btnFinishHome").click()
            page.wait_for_timeout(50)
            assert_true(
                page.locator("#home").is_visible() and not page.locator("#practice").is_visible(),
                "clicking 返回目录 returns cleanly to home directory",
                failures,
            )

            # 7. Verify 27-prediction topic word sets replaced old topic sets while keeping 2010-2025 past-exam sets
            expected_p27 = [
                ("p27_social", 86),
                ("p27_edu", 32),
                ("p27_career", 26),
                ("p27_daily", 26),
                ("p27_trait", 36),
                ("p27_life", 78),
                ("p27_lowfreq", 14),
            ]
            for sid, cnt in expected_p27:
                card = page.locator(f".dcard[data-id='{sid}']")
                assert_true(
                    card.is_visible() and f"0 / {cnt}" in card.inner_text(),
                    f"27-prediction topic set {sid} renders with {cnt} items",
                    failures,
                )
            assert_true(
                page.locator(".dcard[data-id='y2025']").is_visible()
                and page.locator(".dcard[data-id='t0']").count() == 0,
                "past-exam topic words preserved and old t0-t6 replaced",
                failures,
            )
            page.locator(".dcard[data-id='p27_social']").click()
            page.wait_for_timeout(40)
            fill_current_sentence_correctly(page)
            page.wait_for_timeout(30)
            assert_true(
                "社会发展" in page.locator("#crumbText").inner_text()
                and "全部正确" in page.locator("#feedback").inner_text(),
                "p27_social opens and validates spelling cleanly",
                failures,
            )

            # 8. Verify 易错练习 category and phrase sets render and validate spelling
            page.locator("#btnHome").click()
            page.wait_for_selector(".dcard[data-id='err_2024_spelling']")
            for sid, cnt in [
                ("err_2024_spelling", 14),
                ("err_2024_phrases", 10),
                ("err_2025_spelling", 10),
                ("err_2025_phrases", 13),
                ("err_2022_2023_spelling", 13),
                ("err_2022_2023_phrases", 20),
            ]:
                card = page.locator(f".dcard[data-id='{sid}']")
                assert_true(
                    card.is_visible() and f"0 / {cnt}" in card.inner_text(),
                    f"易错练习 set {sid} renders with {cnt} items",
                    failures,
                )
            assert_true(
                "6 组易错练习" in page.locator("#hstats").inner_text(),
                "hstats includes 6 组易错练习",
                failures,
            )
            page.locator(".dcard[data-id='err_2022_2023_spelling']").click()
            page.wait_for_timeout(40)
            fill_current_sentence_correctly(page)
            page.wait_for_timeout(30)
            assert_true(
                "易错练习 / 2022–2023 作文错拼词组" in page.locator("#crumbText").inner_text()
                and "全部正确" in page.locator("#feedback").inner_text(),
                "err_2022_2023_spelling opens and validates phrase spelling cleanly",
                failures,
            )

            assert_true(len(page_errors) == 0, f"no page errors ({page_errors})", failures)
            assert_true(len(console_errors) == 0, f"no console errors ({console_errors})", failures)
            browser.close()
    finally:
        httpd.shutdown()

    if failures:
        print(f"\nFAILED ({len(failures)}):")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("\nAll spelling finish confirmation modal E2E tests passed.")
    return 0


if __name__ == "__main__":
    sys.exit(run())
