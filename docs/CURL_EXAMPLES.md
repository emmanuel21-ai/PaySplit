# PaySplit API — cURL Examples

Base URL: http://127.0.0.1:8000

TOKEN="YOUR_TEST_ACCESS_TOKEN"

## Health check
curl http://127.0.0.1:8000/health

## Get profile
curl http://127.0.0.1:8000/api/v1/auth/me -H "Authorization: Bearer $TOKEN"

## Get wallet
curl http://127.0.0.1:8000/api/v1/wallet/me -H "Authorization: Bearer $TOKEN"

## List scheduled splits
curl http://127.0.0.1:8000/api/v1/scheduled-splits/ -H "Authorization: Bearer $TOKEN"

All examples are for local sandbox development. No real payments are made.
