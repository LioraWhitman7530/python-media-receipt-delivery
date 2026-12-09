import os

import pytest

from src.receipt_service import StreamingPayment, issue_receipt


class FakeClient:
    def __init__(self):
        self.calls = []

    def generate_pdf(self, markdown):
        self.calls.append(("pdf", markdown))
        return {"ok": True, "data": "receipt-ref"}

    def send_email(self, to, subject, body):
        self.calls.append(("email", to, subject, body))
        return {"ok": True, "data": {"message_id": "msg-1"}}


def payment(status="settled"):
    return StreamingPayment("pay-1", "creator@example.com", "Mina", "Track", "4.00", "USD", status)


def test_settled_payment_generates_and_delivers_receipt():
    client = FakeClient()
    result = issue_receipt(payment(), client)
    assert result.message_id == "msg-1"
    assert [call[0] for call in client.calls] == ["pdf", "email"]
    assert client.calls[1][1] == "creator@example.com"


def test_pending_payment_is_rejected_before_delivery():
    client = FakeClient()
    with pytest.raises(ValueError, match="not settled"):
        issue_receipt(payment("pending"), client)
    assert client.calls == []
