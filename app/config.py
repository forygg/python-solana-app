import os
from dotenv import load_dotenv


class AppConfig:
	def __init__(self) -> None:
		load_dotenv(override=False)
		self.POLYGON_RPC_URL = os.getenv("POLYGON_RPC_URL", "https://polygon-rpc.com")
		self.TOKEN_ADDRESS = os.getenv("TOKEN_ADDRESS", "")
		self.CHAIN_ID = int(os.getenv("CHAIN_ID", "137"))
		self.COVALENT_API_KEY = os.getenv("COVALENT_API_KEY", "")
		self.PORT = int(os.getenv("PORT", "8080"))
		self.HOST = os.getenv("HOST", "0.0.0.0")
		self.FLASK_ENV = os.getenv("FLASK_ENV", "development")
