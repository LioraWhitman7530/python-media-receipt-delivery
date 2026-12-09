from dataclasses import asdict, dataclass
from typing import Any

from .infrai_client import InfraiClient


@dataclass(frozen=True)
class StreamingPayment:
    payment_id: str
    creator_email: str
    creator_name: str
    title: str
    amount: str
    currency: str
    status: str


@dataclass(frozen=True)
class ReceiptDelivery:
    payment_id: str
    receipt: Any
    message_id: str


def issue_receipt(payment: StreamingPayment, client: InfraiClient) -> ReceiptDelivery:
    if payment.status != "settled":
        raise ValueError("payment is not settled")
    if not payment.creator_email:
        raise ValueError("creator email is required")
    details = asdict(payment)
    markdown = (
        f"# Media payment receipt\n\n"
        f"Creator: {details['creator_name']}\n\n"
        f"Title: {details['title']}\n\n"
        f"Payment: {details['payment_id']}\n\n"
        f"Amount: {details['amount']} {details['currency']}\n"
    )
    generated = client.generate_pdf(markdown)
    receipt = generated["data"]
    delivered = client.send_email(
        payment.creator_email,
        f"Receipt for {payment.title}",
        f"Your receipt is ready. PDF reference: {receipt}",
    )
    return ReceiptDelivery(payment.payment_id, receipt, delivered["data"]["message_id"])
