import httpx

from . import config
from .errors import Problem


def _post_json(client, name, key, path, headers, **kwargs):
    if not key:
        raise Problem(
            503,
            "PROVIDER_NOT_CONFIGURED",
            f"{name} key not set. Try the labelled sample notebook.",
        )
    try:
        response = client.post(path, headers=headers, **kwargs)
        response.raise_for_status()
        return response.json()
    except httpx.TimeoutException:
        raise Problem(
            504,
            "PROVIDER_TIMEOUT",
            f"{name} timed out. Your previous draft is available.",
        )
    except httpx.HTTPStatusError as exc:
        status = exc.response.status_code
        if status == 429:
            raise Problem(
                429,
                "PROVIDER_LIMIT",
                f"{name} reached a usage limit. Try again later.",
            )
        raise Problem(
            502,
            "PROVIDER_REJECTED",
            f"{name} declined the request (HTTP {status}).",
        )
    except (httpx.RequestError, ValueError):
        raise Problem(
            502, "PROVIDER_UNAVAILABLE", f"Could not read a response from {name}."
        )


class Sarvam:
    def __init__(self, key=None, transport=None):
        self.key = config.API_KEY if key is None else key
        self.client = httpx.Client(
            base_url="https://api.sarvam.ai",
            timeout=httpx.Timeout(32, connect=5),
            transport=transport,
        )

    def call(self, path, **kwargs):
        return _post_json(
            self.client,
            "Sarvam",
            self.key,
            path,
            {"api-subscription-key": self.key},
            **kwargs,
        )


class Gemini:
    def __init__(self, key=None, model=None, transport=None):
        self.key = config.GEMINI_API_KEY if key is None else key
        self.model = config.GEMINI_MODEL if model is None else model
        self.client = httpx.Client(
            base_url="https://generativelanguage.googleapis.com",
            timeout=httpx.Timeout(8 if config.API_KEY else 20, connect=3),
            transport=transport,
        )

    def generate_json(
        self, system_prompt, contents, schema, temperature=0, max_tokens=1200
    ):
        return _post_json(
            self.client,
            "Gemini",
            self.key,
            f"/v1beta/models/{self.model}:generateContent",
            {"x-goog-api-key": self.key},
            json={
                "systemInstruction": {"parts": [{"text": system_prompt}]},
                "contents": contents,
                "generationConfig": {
                    "temperature": temperature,
                    "maxOutputTokens": max_tokens,
                    "responseMimeType": "application/json",
                    "responseJsonSchema": schema,
                },
            },
        )


provider = Sarvam()
gemini_provider = Gemini()
