#!/usr/bin/env python3
"""Behavioral tests for temporary source passage ink on translation.html.

Run from the repo root or this directory:
  python3 tests/test_translation_ink.py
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
    port = httpd.server_address[1]
    return httpd, f"http://{HOST}:{port}/translation.html"


def wait_ink_ready(page):
    page.wait_for_function(
        """() => {
          const c = document.getElementById('source-ink');
          const card = document.getElementById('full-source');
          return !!(window.__translationInk && c && card && c.width > 0 && card.clientHeight > 100);
        }"""
    )


def source_point(page, x_ratio=0.45, y_ratio=0.45):
    box = page.locator("#full-source").bounding_box()
    assert box, "source card not visible"
    return box["x"] + box["width"] * x_ratio, box["y"] + box["height"] * y_ratio


def draft_point(page):
    box = page.locator("#full-draft-card").bounding_box()
    assert box, "draft card not visible"
    return box["x"] + box["width"] * 0.5, box["y"] + box["height"] * 0.35


def draw_mouse_stroke(page, x, y, dx=90, dy=50):
    page.mouse.move(x, y)
    page.mouse.down()
    page.mouse.move(x + dx, y + dy, steps=12)
    page.mouse.up()


def dispatch_touch_pointers(page, points, kind):
    """Dispatch pointer events with pointerType=touch for one or two fingers."""
    return page.evaluate(
        """({points, kind}) => {
          const canvas = document.getElementById('source-ink');
          function fire(type, p, extras) {
            const ev = new PointerEvent(type, Object.assign({
              bubbles: true,
              cancelable: true,
              pointerId: p.id,
              pointerType: 'touch',
              isPrimary: p.id === 1,
              clientX: p.x,
              clientY: p.y,
              button: 0,
              buttons: type === 'pointerup' || type === 'pointercancel' ? 0 : 1,
              view: window
            }, extras || {}));
            canvas.dispatchEvent(ev);
          }
          if (kind === 'one-draw') {
            const a = points[0], b = points[1];
            fire('pointerdown', a);
            const steps = 8;
            for (let i = 1; i <= steps; i++) {
              fire('pointermove', {
                id: a.id,
                x: a.x + (b.x - a.x) * i / steps,
                y: a.y + (b.y - a.y) * i / steps
              });
            }
            fire('pointerup', b);
          } else if (kind === 'two-scroll') {
            const a = points[0], b = points[1], dy = points[2].dy;
            fire('pointerdown', a);
            fire('pointerdown', b);
            const steps = 10;
            for (let i = 1; i <= steps; i++) {
              const off = dy * i / steps;
              fire('pointermove', {id: a.id, x: a.x, y: a.y + off});
              fire('pointermove', {id: b.id, x: b.x, y: b.y + off});
            }
            fire('pointerup', {id: a.id, x: a.x, y: a.y + dy});
            fire('pointerup', {id: b.id, x: b.x, y: b.y + dy});
          }
          return {
            scrollY: window.scrollY,
            strokes: window.__translationInk.strokeCount(),
            pixels: window.__translationInk.pixelCount(),
            active: window.__translationInk.isActive()
          };
        }""",
        {"points": points, "kind": kind},
    )


def snapshot_storage(page):
    return page.evaluate(
        """async () => {
          const ls = {};
          for (let i = 0; i < localStorage.length; i++) {
            const k = localStorage.key(i);
            ls[k] = localStorage.getItem(k);
          }
          let idb = [];
          if (indexedDB && indexedDB.databases) {
            try { idb = (await indexedDB.databases()).map(d => d.name); } catch (e) { idb = ['<error>']; }
          }
          const payload = window.KaoyanSync ? window.KaoyanSync.exportBackup() : '';
          return { ls, idb, payload };
        }"""
    )


def assert_true(cond, msg, failures):
    if not cond:
        failures.append(msg)
        print("  FAIL:", msg)
    else:
        print("  OK  :", msg)


def run():
    httpd, url = start_server()
    failures = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(channel="chrome", headless=True, args=["--window-size=1440,900"])
            # ---- Desktop ----
            context = browser.new_context(viewport={"width": 1440, "height": 900}, has_touch=False)
            page = context.new_page()
            page.goto(url, wait_until="domcontentloaded")
            wait_ink_ready(page)

            btn = page.locator("#btn-source-pen")
            assert_true(btn.is_visible(), "floating pen button is visible", failures)
            assert_true(
                page.evaluate("() => getComputedStyle(document.getElementById('btn-source-pen')).position") == "absolute",
                "pen button is floating (absolute), not in header flow",
                failures,
            )
            header_box = page.locator("#full-source .panel-label").bounding_box()
            last_para_box = page.locator("#full-source .en-para").last.bounding_box()
            btn_box = btn.bounding_box()
            assert_true(
                header_box and btn_box and btn_box["y"] > header_box["y"] + header_box["height"],
                "pen button is not fixed at the card header",
                failures,
            )
            assert_true(
                last_para_box and btn_box and btn_box["y"] >= last_para_box["y"] + last_para_box["height"] - 2,
                "pen button does not overlap the last English paragraph",
                failures,
            )

            before = snapshot_storage(page)

            # Toggle pen ON
            btn.click()
            assert_true(page.get_attribute("#btn-source-pen", "aria-pressed") == "true", "pen button shows activated state", failures)
            assert_true(page.evaluate("() => window.__translationInk.isActive()") is True, "pen mode is on", failures)

            # Wheel must still scroll page in pen mode
            page.evaluate("() => window.scrollTo(0, 0)")
            x, y = source_point(page)
            page.mouse.move(x, y)
            page.mouse.wheel(0, 400)
            page.wait_for_timeout(80)
            scrolled = page.evaluate("() => window.scrollY")
            assert_true(scrolled > 40, f"PC wheel still scrolls page in pen mode (scrollY={scrolled})", failures)

            # Scroll back and draw on source card
            page.evaluate("() => window.scrollTo(0, 0)")
            page.wait_for_timeout(40)
            x, y = source_point(page, 0.35, 0.45)
            before_strokes = page.evaluate("() => window.__translationInk.strokeCount()")
            draw_mouse_stroke(page, x, y, 110, 60)
            page.wait_for_timeout(40)
            after_draw = page.evaluate(
                "() => ({strokes: window.__translationInk.strokeCount(), pixels: window.__translationInk.pixelCount()})"
            )
            assert_true(after_draw["strokes"] > before_strokes, f"mouse drag draws a stroke ({after_draw})", failures)
            assert_true(after_draw["pixels"] > 20, f"canvas has ink pixels after mouse drag ({after_draw['pixels']})", failures)

            # Dragging on draft card must not add ink, and draft textarea remains usable
            strokes_before_d = after_draw["strokes"]
            dx, dy = draft_point(page)
            draw_mouse_stroke(page, dx, dy, 80, 40)
            page.wait_for_timeout(40)
            strokes_after_d = page.evaluate("() => window.__translationInk.strokeCount()")
            assert_true(
                strokes_after_d == strokes_before_d,
                f"dragging on draft card does not add ink ({strokes_after_d} vs {strokes_before_d})",
                failures,
            )

            # Ink stays visible after closing pen, but new drags do not draw; wheel still works
            pixels_open = page.evaluate("() => window.__translationInk.pixelCount()")
            btn.click()
            assert_true(page.get_attribute("#btn-source-pen", "aria-pressed") == "false", "pen button inactive after toggle off", failures)
            assert_true(page.evaluate("() => window.__translationInk.isActive()") is False, "pen mode is off", failures)
            pixels_closed = page.evaluate("() => window.__translationInk.pixelCount()")
            assert_true(
                pixels_closed > 20 and pixels_closed >= pixels_open * 0.8,
                "ink remains visible after closing pen (until leave/refresh)",
                failures,
            )

            x, y = source_point(page, 0.55, 0.5)
            draw_mouse_stroke(page, x, y, 80, 40)
            assert_true(
                page.evaluate("() => window.__translationInk.strokeCount()") == strokes_after_d,
                "closing pen restores pointer: drag no longer draws",
                failures,
            )

            page.evaluate("() => window.scrollTo(0, 0)")
            page.mouse.move(*source_point(page))
            page.mouse.wheel(0, 300)
            page.wait_for_timeout(80)
            scrolled2 = page.evaluate("() => window.scrollY")
            assert_true(scrolled2 > 30, f"wheel still scrolls after closing pen (scrollY={scrolled2})", failures)

            # Storage / sync must remain clean
            after = snapshot_storage(page)
            new_ls_keys = sorted(set(after["ls"]) - set(before["ls"]))
            inkish = [k for k in new_ls_keys if "ink" in k.lower() or "annot" in k.lower() or "stroke" in k.lower() or "pen" in k.lower()]
            assert_true(not inkish, f"no new annotation localStorage keys {new_ls_keys}", failures)
            assert_true(after["idb"] == before["idb"] or after["idb"] == [], f"IndexedDB unchanged {before['idb']} -> {after['idb']}", failures)
            assert_true(
                "ink" not in after["payload"].lower() and "stroke" not in after["payload"].lower(),
                "export/sync payload does not contain ink data",
                failures,
            )
            payload_ok = page.evaluate(
                """() => {
                  const p = JSON.parse(window.KaoyanSync.exportBackup());
                  const trKeys = Object.keys(p.translation || {}).sort();
                  return { trKeys, hasInk: 'ink' in (p.translation || {}) || 'annotations' in (p.translation || {}) };
                }"""
            )
            assert_true(
                payload_ok["trKeys"] == ["drafts", "notes", "study"] and not payload_ok["hasInk"],
                f"sync translation keys stay drafts+notes+study ({payload_ok})",
                failures,
            )

            # Switching mode (full -> sentences -> full) on same year keeps ink
            page.evaluate("() => window.scrollTo(0, 0)")
            page.locator("#mode-sent").click()
            page.wait_for_selector("#view-sentences:not([hidden])")
            page.locator("#mode-full").click()
            wait_ink_ready(page)
            page.wait_for_timeout(60)
            kept = page.evaluate("() => ({strokes: window.__translationInk.strokeCount(), pixels: window.__translationInk.pixelCount()})")
            assert_true(kept["strokes"] == strokes_after_d and kept["pixels"] > 20, f"same-year mode switch preserves ink {kept}", failures)

            # Switching year clears ink
            years = page.locator("#year-strip .year-pill")
            assert_true(years.count() >= 2, "year strip has at least two exams", failures)
            years.nth(1).click()
            wait_ink_ready(page)
            page.wait_for_timeout(80)
            left = page.evaluate("() => ({strokes: window.__translationInk.strokeCount(), pixels: window.__translationInk.pixelCount()})")
            assert_true(left["strokes"] == 0 and left["pixels"] == 0, f"switching year clears ink {left}", failures)

            # Draw again, reload must clear
            btn.click()
            wait_ink_ready(page)
            draw_mouse_stroke(page, *source_point(page, 0.4, 0.45), 100, 50)
            page.wait_for_timeout(40)
            assert_true(page.evaluate("() => window.__translationInk.pixelCount()") > 20, "ink exists before refresh", failures)
            page.reload(wait_until="domcontentloaded")
            wait_ink_ready(page)
            refreshed = page.evaluate(
                "() => ({strokes: window.__translationInk.strokeCount(), pixels: window.__translationInk.pixelCount(), active: window.__translationInk.isActive()})"
            )
            assert_true(refreshed["strokes"] == 0 and refreshed["pixels"] == 0 and refreshed["active"] is False, f"refresh clears ink {refreshed}", failures)
            context.close()

            # ---- Narrow / touch viewport ----
            touch_ctx = browser.new_context(
                viewport={"width": 390, "height": 844},
                has_touch=True,
                is_mobile=True,
            )
            tpage = touch_ctx.new_page()
            tpage.goto(url, wait_until="domcontentloaded")
            wait_ink_ready(tpage)
            tpage.locator("#full-source").scroll_into_view_if_needed()
            tpage.wait_for_timeout(60)
            tpage.locator("#btn-source-pen").click()
            tpage.wait_for_timeout(60)
            assert_true(tpage.evaluate("() => window.__translationInk.isActive()") is True, "narrow viewport: pen mode on", failures)

            card_box = tpage.locator("#full-source").bounding_box()
            ax = card_box["x"] + card_box["width"] * 0.35
            ay = card_box["y"] + card_box["height"] * 0.35
            # One finger draws
            one = dispatch_touch_pointers(
                tpage,
                [{"id": 1, "x": ax, "y": ay}, {"id": 1, "x": ax + 80, "y": ay + 50}],
                "one-draw",
            )
            assert_true(one["strokes"] >= 1 and one["pixels"] > 10, f"touch one finger draws {one}", failures)

            # Two fingers scroll the page without drawing extra ink
            tpage.evaluate("() => window.scrollTo(0, 0)")
            tpage.wait_for_timeout(40)
            card_box2 = tpage.locator("#full-source").bounding_box()
            strokes_before_two = one["strokes"]
            mid1x = card_box2["x"] + card_box2["width"] * 0.32
            mid2x = card_box2["x"] + card_box2["width"] * 0.58
            midy = card_box2["y"] + card_box2["height"] * 0.35
            two = dispatch_touch_pointers(
                tpage,
                [
                    {"id": 1, "x": mid1x, "y": midy},
                    {"id": 2, "x": mid2x, "y": midy},
                    {"dy": -180},
                ],
                "two-scroll",
            )
            assert_true(two["scrollY"] > 40, f"two-finger slide scrolls page (scrollY={two['scrollY']})", failures)
            assert_true(
                two["strokes"] == strokes_before_two,
                f"two-finger slide does not draw extra ink ({two['strokes']} vs {strokes_before_two})",
                failures,
            )

            # Pen off: one finger no longer draws
            tpage.locator("#btn-source-pen").click()
            assert_true(tpage.evaluate("() => window.__translationInk.isActive()") is False, "narrow viewport: pen off", failures)
            card_box3 = tpage.locator("#full-source").bounding_box()
            off = dispatch_touch_pointers(
                tpage,
                [
                    {"id": 1, "x": card_box3["x"] + 50, "y": card_box3["y"] + 80},
                    {"id": 1, "x": card_box3["x"] + 120, "y": card_box3["y"] + 120},
                ],
                "one-draw",
            )
            assert_true(off["strokes"] == two["strokes"], "after closing pen, one-finger does not draw", failures)
            touch_ctx.close()
            browser.close()
    finally:
        httpd.shutdown()

    print()
    if failures:
        print(f"{len(failures)} failure(s)")
        for f in failures:
            print(" -", f)
        return 1
    print("All translation-ink behavioral tests passed.")
    return 0


if __name__ == "__main__":
    os.chdir(ROOT)
    sys.exit(run())
