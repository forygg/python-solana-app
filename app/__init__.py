import os
from flask import Flask
from .config import AppConfig


def create_app() -> Flask:
	app = Flask(__name__)
	app.config.from_object(AppConfig())

	from .routes import api_bp
	app.register_blueprint(api_bp)

	return app
