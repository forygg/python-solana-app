from app import create_app
from app.config import AppConfig

app = create_app()

if __name__ == "__main__":
	cfg = AppConfig()
	app.run(host=cfg.HOST, port=cfg.PORT, debug=(cfg.FLASK_ENV == "development"))
