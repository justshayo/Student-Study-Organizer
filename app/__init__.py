from flask import Flask
import os

from app.presentation.routes import presentation


def create_app(test_config=None):
    app = Flask(
        __name__,
        template_folder="../templates",
        static_folder="../static",
    )
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "demo-local-development-key"),
        DATABASE=os.environ.get(
            "STUDENT_STUDY_ORGANIZER_DB",
            os.path.join(app.instance_path, "student_study.db"),
        ),
    )

    if test_config:
        app.config.update(test_config)

    os.makedirs(app.instance_path, exist_ok=True)
    app.register_blueprint(presentation)

    from app.data.repository import DataRepositoryLayer
    app.extensions["data_repository"] = DataRepositoryLayer(app.config["DATABASE"])
    if not os.path.exists(app.config["DATABASE"]):
        app.extensions["data_repository"].initialize()

    return app
