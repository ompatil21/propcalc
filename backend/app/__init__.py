import os
from flask import Flask
from flask_cors import CORS
from flask_pymongo import PyMongo
from flask_jwt_extended import JWTManager
from dotenv import load_dotenv  # to load .env file


# Load environment variables
load_dotenv()

mongo = PyMongo()
jwt = JWTManager()


def create_app():
    app = Flask(__name__)
    from app.routes.properties import bp as properties_bp

    app.register_blueprint(properties_bp)

    # Load config from .env
    mongo_uri = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
    db_name = os.getenv("MONGO_DB_NAME", "investment_property_db")
    app.config["MONGO_URI"] = f"{mongo_uri}/{db_name}"
    jwt_secret = os.getenv("JWT_SECRET_KEY")
    if not jwt_secret:
        raise RuntimeError(
            "JWT_SECRET_KEY is not set. Copy backend/.env.example to backend/.env."
        )
    app.config["JWT_SECRET_KEY"] = jwt_secret

    mongo.init_app(app)
    jwt.init_app(app)

    #  Allow frontend requests
    CORS(
        app,
        supports_credentials=True,
        origins=["http://localhost:3000"],
        allow_headers=["Content-Type", "Authorization"],
        methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "PATCH"],
    )

    # Register routes
    from app.routes.admin import bp as admin_bp
    from app.routes.auth import auth_bp
    from app.routes.simulation_routes import simulation_bp
    from app.routes.taxcalc_routes import taxcalc_bp
    from app.routes.portfolio_routes import portfolio_bp
    from app.routes.user_routes import user_bp
    from app.routes.property import property_bp

    app.register_blueprint(admin_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(simulation_bp, url_prefix="/api/simulation")
    app.register_blueprint(taxcalc_bp, url_prefix="/api/tax-calc")
    app.register_blueprint(portfolio_bp, url_prefix="/api/portfolio")
    app.register_blueprint(user_bp)
    app.register_blueprint(property_bp, url_prefix="/api/property")

    return app
