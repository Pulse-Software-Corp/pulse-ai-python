# Changelog

## 2.1.0 (unreleased)

- Added `client.eval`: datasets, evals and runs for parse and extract.
- Saved configs: a response carries `etag` and `created_by`; `update` and `delete` take `if_match` and raise `ConflictError` on a `409`.
- Tables: `effort` in the config. `tables.run` and `tables.get_result` raise `UnprocessableEntityError` on a `422`.
- `Problem` has `provider`.
- Webhook event names are one type, `WebhookEventName`. It replaces `CreateWebhookRequestEventsItem`, `UpdateWebhookRequestEventsItem`, `WebhookPostResponseEventsItem` and `WebhookResponseBaseEventsItem`, which are removed.

## 2.0.1 (2026-11-03)

- README rewritten for API version 2. No change to the code.

## 2.0.0 (2026-11-03)

- First release for API version 2. It replaces `pulse-python-sdk` 1.x.
