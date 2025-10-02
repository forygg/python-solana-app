# Python Polygon ERC-20 Toolkit

A minimal Flask + web3.py service for interacting with ERC‑20 tokens on Polygon.
Implements:
- Level A: single address balance
- Level B: batch balances
- Level C: top holders
- Level D: top holders with last transfer timestamp
- Level E: token info
- Level F: HTTP server with simple web UI

## How it works
- On-chain reads are done via `web3.py` and your `POLYGON_RPC_URL` (balanceOf, decimals, metadata).
- Top holders are fetched via Covalent API. Last transaction timestamps are also fetched via Covalent.
- A simple HTML page (served at `/`) calls the HTTP endpoints so you can use the app without curl/Postman.

## Requirements
- Python 3.10+
- A Polygon RPC URL (`POLYGON_RPC_URL`)
- A Covalent API key (`COVALENT_API_KEY`)

## Setup
1) Create and activate a virtual environment
```bash
python -m venv .venv
# Windows PowerShell
. .venv/Scripts/Activate.ps1
# or Git Bash
source .venv/Scripts/activate
```

2) Install dependencies
```bash
pip install -r requirements.txt
```

3) Create `.env`
```bash
# If hidden files are blocked, copy .env.example
copy .env.example .env
# Then open .env and set:
# POLYGON_RPC_URL=https://polygon-rpc.com (or your provider)
# COVALENT_API_KEY=... (required for top endpoints)
# CHAIN_ID=137 (Polygon)
# TOKEN_ADDRESS=0x... (optional default token)
```

4) Run the server
```bash
python run.py
```
- Server runs at `http://localhost:8080` by default (configurable via `.env`).

## Using the web UI
- Open `http://localhost:8080/`
- Optionally set `Token address`; it is saved to `localStorage`.
- Use the sections to:
  - Get single balance (human or raw)
  - Get batch balances (human or raw)
  - Get top holders (+ timestamps)
  - Get token info
- Responses are shown directly on the page.

## HTTP API
If `TOKEN_ADDRESS` is set in `.env`, you may omit `token_address` in requests.

- GET `/health`
  - Response: `{ "status": "ok" }`

- GET `/get_balance?address=<addr>&token_address=<token>`
  - Returns human‑readable balance (float)
  - Example response: `{ "balance": 0.01 }`

- GET `/get_balance_raw?address=<addr>&token_address=<token>`
  - Returns raw token units (integer)
  - Example response: `{ "balance": 10000000000000000 }`

- POST `/get_balance_batch`
  - Body: `{ "addresses": ["0x..","0x.."], "token_address": "0x.." }`
  - Response: `{ "balances": [1.23, 0.45] }`

- POST `/get_balance_batch_raw`
  - Body: `{ "addresses": ["0x..","0x.."], "token_address": "0x.." }`
  - Response: `{ "balances": [1230000000000000000, 450000000000000000] }`

- GET `/get_top?n=<N>&token_address=<token>`
  - Returns the top N holders from Covalent
  - Response shape:
    ```json
    {
      "top": [
        { "address": "0x...", "balance": 123.45, "balance_raw": 123450000000000000000 }
      ]
    }
    ```

- GET `/get_top_with_transactions?n=<N>&token_address=<token>`
  - Returns the top N holders and their last transfer timestamp
  - Response shape:
    ```json
    {
      "top": [
        {
          "address": "0x...",
          "balance": 123.45,
          "balance_raw": 123450000000000000000,
          "last_tx_unix": 1712345678,
          "last_tx_iso": "2024-04-05T12:34:38+00:00"
        }
      ]
    }
    ```

- GET `/get_token_info?token_address=<token>`
  - Returns ERC‑20 metadata
  - Example response:
    ```json
    { "symbol": "TBY", "name": "Storage GasToken", "totalSupply": 1000000, "decimals": 18 }
    ```

## CLI/curl examples
- Health
```bash
curl "http://localhost:8080/health"
```

- Single balance (human units)
```bash
curl "http://localhost:8080/get_balance?address=0x51f1774249Fc2B0C2603542Ac6184Ae1d048351d&token_address=0x..."
```

- Batch balances (raw)
```bash
curl -X POST "http://localhost:8080/get_balance_batch_raw" \
  -H "Content-Type: application/json" \
  -d "{\"addresses\":[\"0x51f1774...\",\"0x4830AF4...\"],\"token_address\":\"0x...\"}"
```

- Top holders with timestamps
```bash
curl "http://localhost:8080/get_top_with_transactions?n=5&token_address=0x..."
```

## Configuration reference (.env)
- POLYGON_RPC_URL: Polygon RPC endpoint (required)
- COVALENT_API_KEY: Covalent API key (required for top endpoints)
- CHAIN_ID: EVM chain id (default 137 for Polygon)
- TOKEN_ADDRESS: default token (optional)
- HOST, PORT, FLASK_ENV: Flask server settings

## Notes & limitations
- Balances are precise in raw units. Human units depend on token `decimals`.
- Top holders and timestamps depend on Covalent coverage and rate limits.
