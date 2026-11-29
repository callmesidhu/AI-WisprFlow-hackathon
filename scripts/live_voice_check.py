"""Opt-in provider exercise. Uses generated Malayalam speech, never a person's microphone."""

import argparse
import io
import pathlib
import wave
import struct
import httpx


def mono16k(data):
    with wave.open(io.BytesIO(data)) as audio:
        assert audio.getnchannels() == 1 and audio.getsampwidth() == 2
        rate = audio.getframerate()
        samples = memoryview(audio.readframes(audio.getnframes())).cast("h")
    output = io.BytesIO()
    with wave.open(output, "wb") as writer:
        writer.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
        writer.writeframes(
            b"".join(
                struct.pack("<h", samples[i * rate // 16000])
                for i in range(len(samples) * 16000 // rate)
            )
        )
    return output.getvalue()


def main():
    import uuid

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://localhost:3000/api/v1")
    parser.add_argument(
        "--audio-dir",
        type=pathlib.Path,
        help="Store only the generated test inputs for browser playback",
    )
    args = parser.parse_args()
    with httpx.Client(base_url=args.url, timeout=90) as client:

        def post(path, **kwargs):
            r = client.post(path, **kwargs)
            if r.is_error:
                raise RuntimeError(f"{path}: {r.status_code} {r.text[:300]}")
            return r

        post("/demo/session")
        locale = "ml-IN"
        phrases = client.get("/capabilities").json()["sample_turns"][locale]
        s = post(
            "/conversations", json={"mode": "live", "preferred_locale": locale}
        ).json()
        for i, phrase in enumerate(phrases):
            wav = post(
                "/speech/synthesize", json={"text": phrase, "locale": locale}
            ).content
            audio = mono16k(wav)
            if args.audio_dir:
                args.audio_dir.mkdir(parents=True, exist_ok=True)
                (args.audio_dir / f"turn-{i + 1}.wav").write_bytes(audio)
            transcript = post(
                "/speech/transcribe",
                files={"file": ("turn.wav", audio, "audio/wav")},
                data={"locale": locale},
            ).json()["text"]
            s = post(
                f"/conversations/{s['_id']}/turns",
                json={
                    "text": transcript,
                    "input_locale": locale,
                    "source": "microphone",
                    "revision": s["revision"],
                    "proposal_id": (s.get("pending_action") or {}).get("id"),
                    "client_turn_id": uuid.uuid4().hex,
                },
            ).json()
            print(i + 1, transcript, s["state"], s["reply"], flush=True)
            expected = [
                "needs_clarification",
                "awaiting_confirmation",
                "awaiting_confirmation",
                "saved",
                "ready",
                "ready",
            ][i]
            assert s["state"] == expected, (expected, s["state"])
            if i == 2:
                assert s["draft"]["due_time"].startswith("10:00")
            if i == 4:
                assert s["reply_locale"] == "hi-IN"
            if i == 5:
                assert "Anjali" in s["reply"]
        record = client.get("/reports").json()[0]
        assert record["health_centre_visited"] is False
        assert record["visit_day"] == client.get("/dashboard").json()["today"]
        assert "04:30:00" in record["followup"]["due_at_utc"]
        assert record["observations"][0]["reported_by"] == "family"
        print("Verified live bilingual report and reminder", record["_id"])


if __name__ == "__main__":
    main()
