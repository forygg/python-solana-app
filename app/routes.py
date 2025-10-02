from flask import Blueprint, request, jsonify, render_template
from .config import AppConfig
from .erc20_service import (
	get_balance,
	get_balance_raw,
	get_balance_batch,
	get_balance_batch_raw,
	get_token_info,
	get_decimals,
)
from .covalent_client import get_top_holders_via_covalent, get_last_tx_timestamp_via_covalent
from datetime import datetime, timezone

api_bp = Blueprint("api", __name__)


def _get_token_from_request() -> str:
	config = AppConfig()
	token = request.args.get("token_address") or (request.json or {}).get("token_address") if request.is_json else None
	if token:
		return token
	if config.TOKEN_ADDRESS:
		return config.TOKEN_ADDRESS
	raise ValueError("token_address is required; set TOKEN_ADDRESS in env or pass in request")


def _to_iso(ts: int):
	try:
		return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()
	except Exception:
		return None


@api_bp.route("/", methods=["GET"]) 
def index():
	return render_template("index.html")


@api_bp.route("/health", methods=["GET"]) 
def health():
	return jsonify({"status": "ok"})


# Level C: top holders by raw balance
@api_bp.route("/get_top", methods=["GET"]) 
def api_get_top():
	n_param = request.args.get("n", type=int, default=10)
	if n_param <= 0:
		return jsonify({"error": "n must be > 0"}), 400
	token = _get_token_from_request()
	pairs = []
	try:
		pairs = get_top_holders_via_covalent(token, n_param)
	except Exception as e:
		return jsonify({"error": str(e)}), 500
	try:
		if not pairs:
			return jsonify({"top": []})
		decimals = get_decimals(token)
		scale = 10 ** decimals
		items = []
		for addr, raw in pairs:
			items.append({
				"address": addr,
				"balance": raw / scale,
				"balance_raw": raw,
			})
		return jsonify({"top": items})
	except Exception as e:
		return jsonify({"error": str(e)}), 500


# Level D: top with last tx timestamp
@api_bp.route("/get_top_with_transactions", methods=["GET"]) 
def api_get_top_with_tx():
	n_param = request.args.get("n", type=int, default=10)
	if n_param <= 0:
		return jsonify({"error": "n must be > 0"}), 400
	token = _get_token_from_request()
	pairs = []
	try:
		pairs = get_top_holders_via_covalent(token, n_param)
	except Exception as e:
		return jsonify({"error": str(e)}), 500
	try:
		if not pairs:
			return jsonify({"top": []})
		decimals = get_decimals(token)
		scale = 10 ** decimals
		items = []
		for addr, raw in pairs:
			last_ts = get_last_tx_timestamp_via_covalent(token, addr)
			items.append({
				"address": addr,
				"balance": raw / scale,
				"balance_raw": raw,
				"last_tx_unix": last_ts,
				"last_tx_iso": _to_iso(last_ts) if last_ts else None,
			})
		return jsonify({"top": items})
	except Exception as e:
		return jsonify({"error": str(e)}), 500


# Level A: get_balance
@api_bp.route("/get_balance", methods=["GET"]) 
def api_get_balance():
	address = request.args.get("address")
	if not address:
		return jsonify({"error": "address is required"}), 400
	token = _get_token_from_request()
	try:
		value = get_balance(token, address)
		return jsonify({"balance": value})
	except Exception as e:
		return jsonify({"error": str(e)}), 500


@api_bp.route("/get_balance_raw", methods=["GET"]) 
def api_get_balance_raw():
	address = request.args.get("address")
	if not address:
		return jsonify({"error": "address is required"}), 400
	token = _get_token_from_request()
	try:
		value = get_balance_raw(token, address)
		return jsonify({"balance": value})
	except Exception as e:
		return jsonify({"error": str(e)}), 500


@api_bp.route("/get_balance_batch", methods=["POST"]) 
def api_get_balance_batch():
	if not request.is_json:
		return jsonify({"error": "JSON body required"}), 400
	payload = request.get_json(force=True)
	addresses = payload.get("addresses")
	if not isinstance(addresses, list) or not addresses:
		return jsonify({"error": "addresses array required"}), 400
	token = payload.get("token_address") or AppConfig().TOKEN_ADDRESS
	if not token:
		return jsonify({"error": "token_address is required"}), 400
	try:
		values = get_balance_batch(token, addresses)
		return jsonify({"balances": values})
	except Exception as e:
		return jsonify({"error": str(e)}), 500


@api_bp.route("/get_balance_batch_raw", methods=["POST"]) 
def api_get_balance_batch_raw():
	if not request.is_json:
		return jsonify({"error": "JSON body required"}), 400
	payload = request.get_json(force=True)
	addresses = payload.get("addresses")
	if not isinstance(addresses, list) or not addresses:
		return jsonify({"error": "addresses array required"}), 400
	token = payload.get("token_address") or AppConfig().TOKEN_ADDRESS
	if not token:
		return jsonify({"error": "token_address is required"}), 400
	try:
		values = get_balance_batch_raw(token, addresses)
		return jsonify({"balances": values})
	except Exception as e:
		return jsonify({"error": str(e)}), 500


@api_bp.route("/get_token_info", methods=["GET"]) 
def api_get_token_info():
	token = _get_token_from_request()
	try:
		info = get_token_info(token)
		return jsonify(info)
	except Exception as e:
		return jsonify({"error": str(e)}), 500
