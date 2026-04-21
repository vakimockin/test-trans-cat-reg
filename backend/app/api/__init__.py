from flask import Flask

from app.api.routes.executors import executors_bp
from app.api.routes.insights import insights_bp
from app.api.routes.jobs import jobs_bp
from app.api.routes.transactions import transactions_bp
from app.api.routes.upload import upload_bp


def register_blueprints(app: Flask) -> None:
    app.register_blueprint(upload_bp)
    app.register_blueprint(transactions_bp)
    app.register_blueprint(executors_bp)
    app.register_blueprint(insights_bp)
    app.register_blueprint(jobs_bp)
