import json
import os

from .infrai_client import InfraiClient
from .receipt_service import StreamingPayment, issue_receipt


def main() -> None:
    recipient = os.environ.get("INFRAI_DEMO_RECIPIENT")
    if not recipient:
        raise ValueError("INFRAI_DEMO_RECIPIENT is required")
    payment = StreamingPayment(
        payment_id="pay_2026_001",
        creator_email=recipient,
        creator_name="Mina Chen",
        title="Evening Sessions",
        amount="12.00",
        currency="USD",
        status="settled",
    )
    print(json.dumps(issue_receipt(payment, InfraiClient()), default=str))


if __name__ == "__main__":
    main()
