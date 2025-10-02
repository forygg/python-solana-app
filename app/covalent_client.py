from typing import List, Tuple, Optional
import requests
from .config import AppConfig
from datetime import datetime, timezone

# Covalent Class A endpoint: token holders list
# Docs: https://www.covalenthq.com/docs/api/ (balances & token holders)

BASE_URL = "https://api.covalenthq.com/v1"


def get_top_holders_via_covalent(token_address: str, top_n: int) -> List[Tuple[str, int]]:
	cfg = AppConfig()
	if not cfg.COVALENT_API_KEY:
		return []
	url = f"{BASE_URL}/{cfg.CHAIN_ID}/tokens/{token_address}/token_holders/"
	params = {
		"page-size": max(1, min(top_n, 1000)),
		"key": cfg.COVALENT_API_KEY,
	}
	resp = requests.get(url, params=params, timeout=30)
	resp.raise_for_status()
	data = resp.json()
	items = (data.get("data") or {}).get("items") or []
	result: List[Tuple[str, int]] = []
	for item in items[:top_n]:
		address = item.get("address")
		# balance may be string
		bal_raw = item.get("balance", 0)
		try:
			bal = int(bal_raw)
		except Exception:
			try:
				bal = int(float(bal_raw))
			except Exception:
				bal = 0
		if address:
			result.append((address, bal))
	return result


def _parse_iso_to_unix(ts: str) -> Optional[int]:
	try:
		if ts.endswith("Z"):
			# Python <3.11 friendly
			dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
		else:
			dt = datetime.fromisoformat(ts)
		return int(dt.timestamp())
	except Exception:
		return None


def get_last_tx_timestamp_via_covalent(token_address: str, address: str) -> Optional[int]:
	cfg = AppConfig()
	if not cfg.COVALENT_API_KEY:
		return None
	# transfers_v2 for an address, filtered by contract-address, newest first with page-size=1
	url = f"{BASE_URL}/{cfg.CHAIN_ID}/address/{address}/transfers_v2/"
	params = {
		"contract-address": token_address,
		"page-size": 1,
		"key": cfg.COVALENT_API_KEY,
	}
	try:
		resp = requests.get(url, params=params, timeout=30)
		resp.raise_for_status()
		data = resp.json()
		items = (data.get("data") or {}).get("items") or []
		if not items:
			return None
		# Items may contain multiple transfers; pick the latest event timestamp
		block_time = items[0].get("block_signed_at")
		return _parse_iso_to_unix(block_time) if block_time else None
	except Exception:
		return None
