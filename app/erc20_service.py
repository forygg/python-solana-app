from typing import List, Tuple, Optional, Dict, Any
from web3.types import ChecksumAddress
from .web3_client import get_web3
import json
import os


def _get_erc20_contract(token_address: str):
	w3 = get_web3()
	abi_path = os.path.join(os.path.dirname(__file__), "erc20_abi.json")
	with open(abi_path, "r", encoding="utf-8") as f:
		abi = json.load(f)
	contract = w3.eth.contract(address=w3.to_checksum_address(token_address), abi=abi)
	return contract


def get_decimals(token_address: str) -> int:
	contract = _get_erc20_contract(token_address)
	return contract.functions.decimals().call()


def get_symbol(token_address: str) -> str:
	contract = _get_erc20_contract(token_address)
	return contract.functions.symbol().call()


def get_name(token_address: str) -> str:
	contract = _get_erc20_contract(token_address)
	return contract.functions.name().call()


def get_total_supply(token_address: str) -> int:
	contract = _get_erc20_contract(token_address)
	return int(contract.functions.totalSupply().call())


def get_balance_raw(token_address: str, address: str) -> int:
	contract = _get_erc20_contract(token_address)
	checksum_address: ChecksumAddress = get_web3().to_checksum_address(address)
	return int(contract.functions.balanceOf(checksum_address).call())


def get_balance(token_address: str, address: str) -> float:
	raw = get_balance_raw(token_address, address)
	decimals = get_decimals(token_address)
	return raw / (10 ** decimals)


def get_balance_batch_raw(token_address: str, addresses: List[str]) -> List[int]:
	return [get_balance_raw(token_address, addr) for addr in addresses]


def get_balance_batch(token_address: str, addresses: List[str]) -> List[float]:
	decimals = get_decimals(token_address)
	scale = 10 ** decimals
	return [get_balance_raw(token_address, addr) / scale for addr in addresses]


def get_token_info(token_address: str) -> Dict[str, Any]:
	return {
		"symbol": get_symbol(token_address),
		"name": get_name(token_address),
		"totalSupply": get_total_supply(token_address),
		"decimals": get_decimals(token_address),
	}
