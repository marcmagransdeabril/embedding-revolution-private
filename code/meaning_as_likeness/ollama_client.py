"""A minimal client of a local Ollama server, a drop-in rater for relation_unlabelled.py (same interface as acp_client.AcpRater): `ask` sends
a text prompt in a fresh, stateless request (thinking off unless `think`, no tool, temperature 0, fixed seed) and returns the text of the answer.

Run as a script with a prompt as argument it asks the real server (`python ollama_client.py "say hi"`); with no argument it only prints its
usage, so that `make test-code` does not call a language model.
"""
from __future__ import annotations

import json
import sys
import urllib.request

MODEL = "qwen3.6:35b-a3b"
URL = "http://localhost:11434/api/generate"
THINK_LIMIT = 8192  # tokens of thinking and answer of one request with thinking on


class OllamaError(RuntimeError):
    pass


class OllamaRater:
    def __init__(self, model: str = MODEL, url: str = URL, timeout: float = 3600.0, seed: int = 0, think: bool = False, temperature: float = 0.0):
        self.model, self.url, self.timeout, self.seed, self.think = model, url, timeout, seed, think
        self.temperature = temperature
        self.last_fallback, self.fallbacks = False, 0

    def _generate(self, text: str, think: bool) -> dict:
        body = {"model": self.model, "prompt": text, "think": think, "stream": False,
                "options": {"temperature": self.temperature, "seed": self.seed, "num_ctx": THINK_LIMIT + 4096 if think else 4096, "num_predict": THINK_LIMIT}}  # a smaller context is less memory
        request = urllib.request.Request(self.url, json.dumps(body).encode(), {"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.loads(response.read())
        except OSError as e:
            raise OllamaError(f"the server did not answer: {e}") from e

    def ask(self, text: str) -> str:
        """The answer to `text`. With thinking on, at most THINK_LIMIT tokens (thinking and answer): a thinking that does not stop is cut
        (at about 8 tokens per second a cut costs the time of the limit) and the same request is asked again with thinking off, which
        is noted in `last_fallback` (and counted in `fallbacks`) so that the labels made so can be told. An answer cut with thinking off
        is empty (a warning on stderr): the pairs of the batch are then asked one by one, and a pair with no answer stays unlabelled."""
        self.last_fallback = False
        result = self._generate(text, self.think)
        if self.think and result.get("done_reason") == "length":
            self.last_fallback, self.fallbacks = True, self.fallbacks + 1
            result = self._generate(text, False)
        if result.get("done") and result.get("done_reason") == "stop":
            return result.get("response", "")
        if result.get("done_reason") != "length":
            raise OllamaError(f"the answer did not end normally: {result.get('done_reason')!r}")
        print("warning: answer cut by the limit; no answer", file=sys.stderr, flush=True)
        return ""

    def close(self) -> None:
        pass

    def __enter__(self) -> "OllamaRater":
        return self

    def __exit__(self, *exc) -> None:
        self.close()


def main(argv: list[str]) -> None:
    if not argv:
        print(f"usage: python ollama_client.py PROMPT  (asks {MODEL} at {URL})")
        return
    with OllamaRater() as rater:
        print(rater.ask(" ".join(argv)))


if __name__ == "__main__":
    main(sys.argv[1:])
