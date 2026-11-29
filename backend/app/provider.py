import httpx

from . import config
from .errors import Problem


class Sarvam:
    def __init__(self, key=None, transport=None):
        self.key = config.API_KEY if key is None else key
        self.client = httpx.Client(
            base_url="https://api.sarvam.ai",
            timeout=httpx.Timeout(32, connect=5),
            transport=transport,
        )

    def call(self, path, **kwargs):
        if not self.key:
            raise Problem(
                503,
                "PROVIDER_NOT_CONFIGURED",
                "Sarvam key not set. Try the labelled sample notebook.",
            )
        try:
            response = self.client.post(
                path, headers={"api-subscription-key": self.key}, **kwargs
            )
            response.raise_for_status()
            return response.json()
        except httpx.TimeoutException:
            raise Problem(
                504,
                "PROVIDER_TIMEOUT",
                "Sarvam timed out. Your previous draft is available.",
            )
        except httpx.HTTPStatusError as exc:
            status = exc.response.status_code
            if status == 429:
                raise Problem(
                    429,
                    "PROVIDER_LIMIT",
                    "Sarvam reached a usage limit. Try again later.",
                )
            raise Problem(
                502,
                "PROVIDER_REJECTED",
                f"Sarvam declined the request (HTTP {status}).",
            )
        except (httpx.RequestError, ValueError):
            raise Problem(
                502, "PROVIDER_UNAVAILABLE", "Could not read a response from Sarvam."
            )


provider = Sarvam()
