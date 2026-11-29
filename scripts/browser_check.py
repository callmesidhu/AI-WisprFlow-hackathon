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
    parser.add_argument("--mobile", action="store_true")
    parser.add_argument("--drop-response", action="store_true")
    args = parser.parse_args()
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        viewport = (
            {"width": 390, "height": 844}
            if args.mobile
            else {"width": 1440, "height": 900}
        )
        context = browser.new_context(viewport=viewport)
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
            page.set_viewport_size(viewport)
        button("Try the sample visit").click()
        page.wait_for_url(re.compile(r".*/conversation/[0-9a-f]{32}"))
        for i in range(4):
            action = "Use sample turn"
            if i == 2 and args.drop_response:
                lost_turn = []

                def lose_response(route):
                    lost_turn.append(route.request.post_data_json["client_turn_id"])
                    assert route.fetch().ok
                    route.abort()

                page.route("**/turns", lose_response, times=1)
                button(action).click()
                action = "Retry"
            with page.expect_response(lambda r: r.url.endswith("/turns")) as reply:
                button(action).click()
            result = reply.value.json()
            if i == 2:
                if args.drop_response:
                    assert (
                        reply.value.request.post_data_json["client_turn_id"]
                        == lost_turn[0]
                    )
                expect(
                    page.get_by_text("Follow-up · Updated", exact=True)
                ).to_be_visible()
                expect(
                    page.get_by_text(re.compile("Previously .*09:00"))
                ).to_be_visible()
                if args.screens:
                    page.screenshot(path=args.screens / "review-correction.png")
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
        page.get_by_role(
            "tab" if args.mobile else "button",
            name="Follow-ups",
            exact=True,
        ).click()
        expect(page.get_by_text(re.compile("Anjali")).first).to_be_visible()
        assert not errors, errors
        print("Passed browser sample, report deep-link reload and reminder navigation.")
        browser.close()


if __name__ == "__main__":
    main()
