import json
import os
import time
from typing import Any, Callable
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class InfraiError(RuntimeError):
    def __init__(self, code: str, detail: Any, status: int):
        super().__init__(f"{code}: {detail}")
        self.code = code
        self.status = status
        self.detail = detail


class InfraiClient:
    def __init__(self, transport: Callable[..., Any] | None = None):
        self.key = os.environ.get("INFRAI_API_KEY", "")
        if not self.key:
            raise ValueError("INFRAI_API_KEY is required")
        base_url="https://api.infrai.cc/v1"
        self.base_url = base_url
        self.transport = transport or urlopen

    def request(self, method: str, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        body = json.dumps(payload).encode("utf-8")
        request = Request(
            self.base_url + path,
            data=body,
            headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"},
            method=method,
        )
        for attempt in range(3):
            try:
                response = self.transport(request, timeout=30)
                status = getattr(response, "status", 200)
                raw = response.read()
            except HTTPError as error:
                status = error.code
                raw = error.read()
                if status == 429 and attempt < 2:
                    delay = error.headers.get("Retry-After")
                    time.sleep(float(delay) if delay else 2**attempt)
                    continue
                if status >= 500:
                    raise InfraiError("transport_error", str(error), status) from error
            except URLError as error:
                raise InfraiError("transport_error", str(error), 0) from error
            envelope = json.loads(raw.decode("utf-8"))
            if not envelope.get("ok"):
                error = envelope.get("error") or {"code": "request_rejected"}
                raise InfraiError(error.get("code", "request_rejected"), error, status)
            return envelope
        raise InfraiError("request_rejected", "retry limit reached", 429)

    def generate_pdf(self, markdown: str) -> dict[str, Any]:
        return self.request("POST", "/pdf/generate", {
            "markdown": markdown,
            "page_size": "A4",
            "store": True,
        })

    def send_email(self, to: str, subject: str, body: str) -> dict[str, Any]:
        return self.request("POST", "/email/send", {"to": to, "subject": subject, "body": body})
