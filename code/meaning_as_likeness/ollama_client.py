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


class OllamaError(RuntimeError):
    pass


class OllamaRater:
    def __init__(self, model: str = MODEL, url: str = URL, timeout: float = 3600.0, seed: int = 0, think: bool = False):
        self.model, self.url, self.timeout, self.seed, self.think = model, url, timeout, seed, think

    def ask(self, text: str) -> str:
        """The answer to `text`. An answer cut by the limit of the context (a long thinking) is asked again once with a larger context;
        if it is cut again, the answer is empty (a warning on stderr): the pairs of the batch are then asked one by one, and a pair that
        still gets no answer stays unlabelled."""
        for num_ctx in ((8192, 32768) if not self.think else (32768, 65536)):
            body = {"model": self.model, "prompt": text, "think": self.think, "stream": False,
                    "options": {"temperature": 0, "seed": self.seed, "num_ctx": num_ctx}}
            request = urllib.request.Request(self.url, json.dumps(body).encode(), {"Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    result = json.loads(response.read())
            except OSError as e:
                raise OllamaError(f"the server did not answer: {e}") from e
            if result.get("done") and result.get("done_reason") == "stop":
                return result.get("response", "")
            if result.get("done_reason") != "length":
                raise OllamaError(f"the answer did not end normally: {result.get('done_reason')!r}")
        print("warning: answer cut by the limit of the context twice; no answer", file=sys.stderr, flush=True)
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
