from flask import Flask, jsonify
import config
from errors import register_error_handlers
from routes.patients import patients_bp

app = Flask(__name__)

register_error_handlers(app)
app.register_blueprint(patients_bp)


@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint required on all services."""
    return jsonify({
        "service": config.SERVICE_NAME,
        "status": "UP",
    }), 200


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=config.SERVICE_PORT,
        debug=True,
    )
