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
            audio_replies = []
            page.on(
                "response",
                lambda r: (
                    audio_replies.append(r)
                    if r.url.endswith("/speech/synthesize")
                    else None
                ),
            )
            with (
                page.expect_response(
                    lambda r: r.url.endswith("/speech/transcribe"), timeout=90000
                ) as transcript,
                page.expect_response(
                    lambda r: r.url.endswith("/turns"), timeout=90000
                ) as response,
            ):
                record.click()
                expect(
                    page.get_by_role("button", name="Pause conversation", exact=True)
                ).to_be_enabled()
                # No second click. Real audio levels drive the automatic send.
            data = response.value.json()
            heard = transcript.value.json()
            assert data.get("state") == goal, (heard, data)
            if i == 1:
                assert data["draft"].get("observations") and data["draft"].get(
                    "due_day"
                ), (heard, data)
            rearmed = page.get_by_role("button", name="Finish turn now", exact=True)
            expect(rearmed).to_be_enabled(timeout=45000)
            assert audio_replies and audio_replies[0].body().startswith(b"RIFF")
            timings = [
                round(item.request.timing["responseEnd"] / 1000, 2)
                for item in (transcript.value, response.value, audio_replies[0])
            ]
            print(f"Turn {i} seconds (transcript, reply, audio): {timings}", flush=True)
            page.get_by_role("button", name="Pause conversation", exact=True).click()
            expect(record).to_be_enabled()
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
                followup = next(
                    f for f in data["review_fields"] if f["key"] == "followup"
                )
                assert followup["changed"] and "09:00 IST" in followup["previous"]
            if i == 4:
                report_id = data["result"]["record_id"]
                assert data["result"]["followup_id"]
            if i == 5:
                assert data["reply_locale"] == "hi-IN"
                assert "बच्ची" not in data["reply"]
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
