#!/usr/bin/env python3
"""End-to-end Playwright tests for writing.html (2022-2026), bottom-left floating word counter, and 24-line sheet.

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

            # 2. Verify 5 years (2022-2026) and bottom-left floating word-count panel
            assert_true(page.locator("#year-strip .year-pill").count() == 5, "writing page renders 5 years (2022-2026)", failures)
            assert_true(page.locator("#paper-meter").count() == 0, "bulky side paper-meter panel removed", failures)
            fab = page.locator("#word-fab")
            assert_true(fab.is_visible(), "bottom-left floating word-fab is visible", failures)
            fab_geom = page.evaluate(
                """() => {
                  const el = document.getElementById('word-fab');
                  const cs = getComputedStyle(el);
                  const r = el.getBoundingClientRect();
                  return { pos: cs.position, left: r.left, bottom: window.innerHeight - r.bottom, w: r.width, h: r.height };
                }"""
            )
            assert_true(
                fab_geom["pos"] == "fixed" and fab_geom["left"] < 40 and fab_geom["bottom"] < 40 and fab_geom["w"] < 180,
                f"word-fab is compact and fixed at bottom-left ({fab_geom})",
                failures,
            )
            assert_true(page.locator("#wf-drawer").is_hidden(), "typography drawer starts collapsed", failures)

            # 2b. Click word-fab to expand typography panel and verify font-size, letter-spacing, word-spacing controls
            page.locator("#btn-word-fab-toggle").click()
            assert_true(page.locator("#wf-drawer").is_visible(), "clicking word-fab expands typography drawer", failures)
            page.evaluate(
                """() => {
                  const setRange = (id, v) => {
                    const el = document.getElementById(id);
                    el.value = String(v);
                    el.dispatchEvent(new Event('input', { bubbles: true }));
                  };
                  setRange('rng-font-size', 26);
                  setRange('rng-letter-spacing', 0.12);
                  setRange('rng-word-spacing', 0.40);
                }"""
            )
            page.wait_for_timeout(60)
            css_vals = page.evaluate(
                """() => {
                  const cs = getComputedStyle(document.getElementById('writing-textarea'));
                  return { fs: cs.fontSize, ls: cs.letterSpacing, ws: cs.wordSpacing };
                }"""
            )
            assert_true(
                css_vals["fs"] == "26px" and float(css_vals["ls"].replace("px", "")) > 2 and float(css_vals["ws"].replace("px", "")) > 8,
                f"typography sliders update textarea font-size, letter-spacing & word-spacing ({css_vals})",
                failures,
            )
            # Reset and collapse via outside click
            page.locator("#btn-typo-reset").click()
            page.wait_for_timeout(40)
            assert_true(
                page.evaluate("() => getComputedStyle(document.getElementById('writing-textarea')).fontSize") == "21.5px",
                "reset button restores default typography",
                failures,
            )
            page.locator("header.page-hero").click()
            assert_true(page.locator("#wf-drawer").is_hidden(), "clicking outside collapses typography drawer", failures)

            # 3. Verify all 5 Part B charts (2026-2022) load cleanly & layout rules (PC split, vertical chart, lightbox)
            page.locator("#btn-part-b").click()
            for year in [2026, 2025, 2024, 2023, 2022]:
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

            pc_layout = page.evaluate(
                """() => {
                  const p = document.getElementById('prompt-card').getBoundingClientRect();
                  const s = document.querySelector('.exam-sheet-col').getBoundingClientRect();
                  const d = document.querySelector('.prompt-dir-box').getBoundingClientRect();
                  const iw = document.querySelector('.prompt-img-wrap').getBoundingClientRect();
                  return { pRight: p.right, sLeft: s.left, pTop: p.top, sTop: s.top, dBottom: d.bottom, iwTop: iw.top };
                }"""
            )
            assert_true(
                pc_layout["pRight"] <= pc_layout["sLeft"] + 2 and abs(pc_layout["pTop"] - pc_layout["sTop"]) < 20,
                f"PC layout puts prompt left and answer sheet right ({pc_layout})",
                failures,
            )
            assert_true(
                pc_layout["dBottom"] <= pc_layout["iwTop"] + 2,
                f"Part B chart stacks vertically below directions ({pc_layout})",
                failures,
            )
            page.locator("#prompt-chart-img").click()
            assert_true(page.locator("#chart-lightbox").is_visible(), "clicking chart opens lightbox", failures)
            page.locator("#chart-lightbox").click()
            assert_true(page.locator("#chart-lightbox").is_hidden(), "clicking lightbox closes it", failures)

            # 4. Write a 2026 Part B essay and check word count & AI prompt
            essay_2026_b = (
                "The column chart clearly illustrates the results of a survey on people's views regarding "
                "the benefits of children's outdoor activities. Satisfying curiosity and enhancing observation "
                "ability top the list, accounting for 54.6% and 54.5% respectively, while building physical "
                "fitness and strengthening parent-child interaction account for 37.2% and 33.2%.\n\n"
                "Nowadays, many children spend too much time indoors with electronic screens, so parents "
                "increasingly recognize outdoor exploration as vital for stimulating curiosity, improving "
                "observation, keeping fit, and fostering closer family bonds.\n\n"
                "Therefore, parents and communities should work together to create more outdoor opportunities "
                "so children can achieve well-rounded development."
            )
            page.locator("#year-strip .year-pill[data-year='2026']").click()
            page.locator("#btn-part-b").click()
            assert_true(page.locator("#meter-target").inner_text().strip() == "/ 150 词", "Part B target shows / 150 词", failures)
            page.locator("#writing-textarea").fill(essay_2026_b)
            page.wait_for_timeout(450)

            words_val = int(page.locator("#meter-words").inner_text().strip())
            assert_true(90 < words_val < 130, f"word count measured accurately ({words_val})", failures)

            # Test AI grading prompt copy (2026 Part B includes chart data + 15pt rubric)
            page.locator("#btn-copy-ai-grade").click()
            page.wait_for_timeout(80)
            copied_b = page.evaluate("() => navigator.clipboard.readText()")
            assert_true(
                "2026 年考研英语（二）Part B" in copied_b
                and "54.60%" in copied_b
                and "13–15 分（第五档）" in copied_b
                and "Satisfying curiosity" in copied_b,
                "2026 Part B AI grading prompt includes directions, chart summary, essay, and 15pt rubric",
                failures,
            )

            # Test overflow detection (> 24 lines) on the 24-line answer sheet
            long_text = "\n".join([f"Line {i}: This is a sample sentence to test 24-line overflow." for i in range(1, 28)])
            page.locator("#writing-textarea").fill(long_text)
            page.wait_for_timeout(100)
            assert_true(
                "is-overflow" in (page.locator("#sheet-inner").get_attribute("class") or ""),
                "exceeding 24 lines triggers overflow styling on sheet",
                failures,
            )
            assert_true(
                "is-warn" in (fab.get_attribute("class") or ""),
                "overflow sets subtle warn border on floating word-fab",
                failures,
            )

            # Restore clean essay & wait for persistence
            page.locator("#writing-textarea").fill(essay_2026_b)
            page.wait_for_timeout(450)

            # 5. Verify 2026 Part A AI grading prompt (10pt rubric) & persistence
            page.locator("#btn-part-a").click()
            assert_true(page.locator("#meter-target").inner_text().strip() == "/ 100 词", "Part A target shows / 100 词", failures)
            essay_2026_a = (
                "Dear Jack,\n\nThank you so much for sharing the wonderful video of your family's travel in China. "
                "I really enjoyed watching it and would love to learn more about the cities you visited.\n\nBest regards,\nLi Ming"
            )
            page.locator("#writing-textarea").fill(essay_2026_a)
            page.wait_for_timeout(450)
            page.locator("#btn-copy-ai-grade").click()
            page.wait_for_timeout(80)
            copied_a = page.evaluate("() => navigator.clipboard.readText()")
            assert_true(
                "2026 年考研英语（二）Part A" in copied_a and "9–10 分（第五档）" in copied_a and "Dear Jack" in copied_a,
                "2026 Part A AI grading prompt includes directions, essay, and 10pt rubric",
                failures,
            )

            # 6. Verify Home page reflects saved writing progress (2 / 10)
            page.goto(f"{base_url}/index.html", wait_until="domcontentloaded")
            prog_text = page.locator("#idx-prog-writing").inner_text()
            assert_true("2" in prog_text and "10" in prog_text, f"home card shows writing progress ({prog_text})", failures)

            # 7. Verify spelling.html unified to 24 lines & links to writing.html
            page.goto(f"{base_url}/spelling.html", wait_until="domcontentloaded")
            assert_true(page.locator("a[href='writing.html']").is_visible(), "spelling topnav links to writing.html", failures)
            page.locator(".dcard").first.click()
            page.wait_for_selector("#sheetLines")
            spelling_rows = page.evaluate(
                """() => {
                  const el = document.getElementById('sheetLines');
                  const cs = getComputedStyle(el);
                  return Math.round(parseFloat(cs.minHeight) / parseFloat(cs.lineHeight));
                }"""
            )
            assert_true(spelling_rows == 24, f"spelling.html answer sheet unified to 24 lines (got {spelling_rows})", failures)

            assert_true(len(page_errors) == 0, f"no page errors ({page_errors})", failures)
            assert_true(len(console_errors) == 0, f"no console errors ({console_errors})", failures)

            # 8. Mobile viewport (390x844) stacks prompt vertically above answer sheet
            page.set_viewport_size({"width": 390, "height": 844})
            page.goto(f"{base_url}/writing.html", wait_until="domcontentloaded")
            page.wait_for_selector("#writing-textarea")
            mob_layout = page.evaluate(
                """() => {
                  const p = document.getElementById('prompt-card').getBoundingClientRect();
                  const s = document.querySelector('.exam-sheet-col').getBoundingClientRect();
                  return { pBottom: p.bottom, sTop: s.top };
                }"""
            )
            assert_true(
                mob_layout["pBottom"] <= mob_layout["sTop"] + 2,
                f"mobile viewport stacks prompt above answer sheet ({mob_layout})",
                failures,
            )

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
