import hashlib
import hmac
import json
from concurrent.futures import ThreadPoolExecutor

import requests

secret = b"learning-secret"


def send_webhook(event):
    raw_body = json.dumps(event).encode("utf-8")
    sig = hmac.new(secret, raw_body, digestmod=hashlib.sha256).hexdigest()

    url = "http://127.0.0.1:8000/api/"

    response = requests.post(
        url,
        data=raw_body,
        headers={
            "Content-Type": "application/json",
            "X-Webhook-Signature": sig,
        },
    )

    print(response.status_code)
    print(response.text)


event = {"event": "payment.success", "payment_id": "pay_concurrent_001", "amount": 5000}

with ThreadPoolExecutor(max_workers=2) as executor:
    f1 = executor.submit(send_webhook, event)
    f2 = executor.submit(send_webhook, event)
    f1.result()
    f2.result()
