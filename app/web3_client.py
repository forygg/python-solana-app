from typing import Optional
from web3 import Web3
from .config import AppConfig


_w3: Optional[Web3] = None


def get_web3() -> Web3:
	global _w3
	if _w3 is None:
		config = AppConfig()
		_w3 = Web3(Web3.HTTPProvider(config.POLYGON_RPC_URL, request_kwargs={"timeout": 30}))
		if not _w3.is_connected():
			raise RuntimeError("Failed to connect to Polygon RPC. Check POLYGON_RPC_URL.")
	return _w3
