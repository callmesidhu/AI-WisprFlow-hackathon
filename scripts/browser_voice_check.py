"""Live Chrome/Sarvam integration with a virtual audio input. Never opens a physical microphone."""

import argparse
import pathlib
import re

from browser_check import enable_semantics
from playwright.sync_api import expect, sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "audio_dir",
        type=pathlib.Path,
        help="Six generated WAVs from live_voice_check.py",
    )
    parser.add_argument("--url", default="http://localhost:3000")
    args = parser.parse_args()
    url = args.url.rstrip("/") + "/home"
    state = None
    expected = [
        "needs_clarification",
        "awaiting_confirmation",
        "awaiting_confirmation",
        "saved",
        "ready",
        "ready",
    ]
    with sync_playwright() as p:
        for i, goal in enumerate(expected, 1):
            audio = (args.audio_dir / f"turn-{i}.wav").resolve(strict=True)
            browser = p.chromium.launch(
                channel="chrome",
                args=[
                    "--use-fake-device-for-media-stream",
                    "--use-fake-ui-for-media-stream",
                    "--use-file-for-fake-audio-capture=" + str(audio) + "%noloop",
                ],
            )
            context = browser.new_context(
                storage_state=state,
                permissions=["microphone"],
                viewport={"width": 1280, "height": 900},
            )
            page = context.new_page()
            page.goto(url)
            enable_semantics(page)
            if i == 1:
                page.get_by_role("button", name=re.compile("Talk to AshaSathi")).click()
                page.wait_for_url(re.compile(r".*/conversation/[a-f0-9]{32}"))
                url = page.url
            record = page.get_by_role("button", name="Record a turn", exact=True)
            with (
                page.expect_response(
                    lambda r: r.url.endswith("/speech/synthesize"), timeout=90000
                ) as speech,
                page.expect_response(
                    lambda r: r.url.endswith("/turns"), timeout=90000
                ) as response,
            ):
                record.click()
                expect(
                    page.get_by_role("button", name="Pause conversation", exact=True)
                ).to_be_enabled()
                # No second click. Real audio levels drive the automatic send.
            assert speech.value.body().startswith(b"RIFF")
            rearmed = page.get_by_role("button", name="Finish turn now", exact=True)
            expect(rearmed).to_be_enabled(timeout=45000)
            page.get_by_role("button", name="Pause conversation", exact=True).click()
            expect(record).to_be_enabled()
            data = response.value.json()
            assert response.value.request.post_data_json["input_locale"] == "ml-IN"
            if i != 5:
                assert data["reply_locale"] == "ml-IN"
            print(i, data.get("state"), data.get("reply"), flush=True)
            assert data.get("state") == goal, data
            if i == 1:
                from datetime import datetime
                from zoneinfo import ZoneInfo

                assert data["draft"]["visit_day"] == str(
                    datetime.now(ZoneInfo("Asia/Kolkata")).date()
                )
            if i == 3:
                assert data["draft"]["due_time"].startswith("10:00")
            if i == 4:
                report_id = data["result"]["record_id"]
                assert data["result"]["followup_id"]
            if i == 5:
                assert data["reply_locale"] == "hi-IN"
            if i == 6:
                assert "Anjali" in data["reply"]
                page.goto(args.url + "/reports/" + report_id)
                enable_semantics(page)
                expect(
                    page.get_by_text("English source", exact=False).first
                ).to_be_visible()
            state = context.storage_state()
            browser.close()
    print(
        "Verified six automatically submitted virtual microphone turns, spoken playback, re-arming, pause and persistent report."
    )


if __name__ == "__main__":
    main()
