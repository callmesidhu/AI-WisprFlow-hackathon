"""Run against the served Flutter release. Requires Playwright and Chrome."""

import argparse
import pathlib
import re
from playwright.sync_api import sync_playwright, expect


def enable_semantics(page):
    placeholder = page.locator("flt-semantics-placeholder")
    placeholder.wait_for(state="attached", timeout=30000)
    placeholder.evaluate("(e) => e.click()")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://localhost:3000")
    parser.add_argument("--screens", type=pathlib.Path)
    args = parser.parse_args()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(args.url.rstrip("/") + "/home")
        enable_semantics(page)
        button = lambda name: page.get_by_role("button", name=name, exact=True)
        expect(button("Try the sample visit")).to_be_visible()
        if args.screens:
            args.screens.mkdir(parents=True, exist_ok=True)
            for width, height in [(360, 800), (390, 844), (768, 1024), (1440, 900)]:
                page.set_viewport_size({"width": width, "height": height})
                page.wait_for_timeout(300)
                page.screenshot(path=args.screens / f"home-{width}.png")
        button("Try the sample visit").click()
        page.wait_for_url(re.compile(r".*/conversation/[0-9a-f]{32}"))
        for i in range(4):
            with page.expect_response(lambda r: r.url.endswith("/turns")) as reply:
                button("Use sample turn").click()
            result = reply.value.json()
            assert (
                result["state"]
                == [
                    "needs_clarification",
                    "awaiting_confirmation",
                    "awaiting_confirmation",
                    "saved",
                ][i]
            ), result
        button("Open saved report").click()
        page.wait_for_url(re.compile(r".*/reports/[0-9a-f]{32}"))
        expect(
            page.get_by_text("Health centre not visited.", exact=False).first
        ).to_be_visible()
        page.reload()
        enable_semantics(page)
        expect(page.get_by_text("English source", exact=False).first).to_be_visible()
        button("Follow-ups").click()
        expect(page.get_by_text(re.compile("Anjali")).first).to_be_visible()
        assert not errors, errors
        print("Passed browser sample, report deep-link reload and reminder navigation.")
        browser.close()


if __name__ == "__main__":
    main()
