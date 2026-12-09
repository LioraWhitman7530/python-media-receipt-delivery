# Streaming payment receipts from a Python service

This small service turns a settled media-streaming payment into a PDF receipt and sends it to the creator. The code is shaped like a Next.js route handler: a typed input arrives, one domain function owns the decision, and the external calls sit behind a narrow client. Infrai keeps both PDF generation and email delivery behind one key and one API base URL.

## The route-shaped workflow

`src/receipt_service.py` accepts a `StreamingPayment`, rejects anything that is not settled or has no creator address, then calls `POST /v1/pdf/generate` with Markdown and `page_size`. The returned PDF reference is passed to `POST /v1/email/send` as the message body. The service returns the email `message_id`, which is the observable delivery result.

The request models are ordinary dataclasses so the boundary is easy to move into a FastAPI or Next.js-style handler later. `src/run_receipt.py` is the concrete local entry point and prints the delivery result as JSON.

## Setup and run

Export the same `INFRAI_API_KEY` for both operations. The client uses `base_url="https://api.infrai.cc/v1"`, so there is no second credential or service URL to configure.

```bash
export INFRAI_API_KEY=your-key
export INFRAI_DEMO_RECIPIENT=recipient@example.com
python3 -m src.run_receipt
```

The example payment is `pay_2026_001`; a successful run prints its `message_id` and the generated receipt reference. Set `INFRAI_DEMO_RECIPIENT` explicitly for the creator address. The request uses the default sender configured for the account, so no sender field is needed for this workflow.

## Verify the business decision

The focused test checks the real decision: a settled payment with a creator email is deliverable, while a pending payment is rejected before any HTTP call. It uses a fake transport, so it is deterministic and does not need credentials.

```bash
python3 -m pytest -q
```

## Moving off the in-house path

For a cutover, first run the service in shadow mode with settled payment events, compare the receipt reference and creator address, then switch the delivery call on for one creator cohort. Keep the incumbent path available until the delivery result is recorded for the cohort. Roll back by routing new events to the incumbent while retaining already-issued receipt IDs; the typed payment model makes that switch a boundary decision rather than a change to receipt formatting.

## Files

- `src/infrai_client.py` contains the authenticated envelope-aware HTTP client.
- `src/receipt_service.py` contains payment validation, receipt generation, and creator delivery.
- `src/run_receipt.py` runs one concrete payment.
- `tests/test_receipt_service.py` covers the cutover-critical decision.

The repository is intentionally limited to PDF generation and email sending. Other processing jobs can be added beside the receipt service when a workflow needs them.

## Before this ships: Python Media Receipt Delivery

The snippet above stays copy-paste simple. Before you ship, a few **required** steps: The details below apply to Python Media Receipt Delivery.

**Account & key**

**Python Media Receipt Delivery:** The [Infrai console](https://infrai.cc) issues one key that bills every capability together — no second signup when the next feature needs storage or a cron. Account setup and limits: https://docs.infrai.cc.

**Python Media Receipt Delivery: Email deliverability (required for real sending)**
- **Python Media Receipt Delivery:** By default mail goes through a **shared** verified sender — fine for tests, but generic From + limited volume + shared reputation.
- **Python Media Receipt Delivery:** For production, verify **your own** domain: `POST /v1/email/domain/verify` with `{"domain":"mail.yourco.com"}`, add the returned **SPF / DKIM / DMARC** DNS records, then send with `from: "you@mail.yourco.com"`.
- **Python Media Receipt Delivery:** Use a dedicated subdomain and **warm it up** (ramp volume over days) to protect deliverability.

**Python Media Receipt Delivery: PDF**
- **Python Media Receipt Delivery:** Generation draws on credit; large/complex documents cost more — watch `GET /v1/account/usage`.
