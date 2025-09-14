#!/usr/bin/env bash
curl -X POST http://localhost:8000/upload \
  -H 'Content-Type: application/json' \
  -d @api_examples/upload.json | jq
