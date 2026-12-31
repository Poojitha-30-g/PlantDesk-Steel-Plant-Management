import os

from dotenv import load_dotenv
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def create_app(test_config=None):
    load_dotenv()
    app = Flask(__name__)

    app.config.update(
        SECRET_KEY=os.getenv(
            "SECRET_KEY",
            "local-development-key-change-before-sharing"
        ),
        SQLALCHEMY_DATABASE_URI=os.getenv(
            "DATABASE_URL",
            "sqlite:///steelplant.db"
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    from app import models
    from app.routes import main

    app.register_blueprint(main)

    with app.app_context():
        db.create_all()

        # Explicit one-time cleanup for the known accidental demo material.
        cleanup_code = os.getenv("PLANTDESK_CLEANUP_TEST_MATERIAL", "").strip()
        if cleanup_code:
            from app.seed import remove_confirmed_test_material
            app.logger.warning(remove_confirmed_test_material(cleanup_code))

        # A new installation starts with clearly identified sample records.
        if models.Material.query.count() == 0:
            from app.seed import add_sample_data
            add_sample_data()

    return app
