from flask import Flask, jsonify
from werkzeug.exceptions import HTTPException
import config

app = Flask(__name__)


# ---------------------------------
# Health Check
# ---------------------------------

@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "service": config.SERVICE_NAME,
        "status": "UP"
    }), 200


# ---------------------------------
# Common HTTP Error Handler
# ---------------------------------

@app.errorhandler(HTTPException)
def handle_http_error(error):

    code = "NOT_FOUND" if error.code == 404 else "HTTP_ERROR"

    return jsonify({
        "error": {
            "code": code,
            "message": error.description
        }
    }), error.code


# ---------------------------------
# General Error Handler
# ---------------------------------

@app.errorhandler(Exception)
def handle_general_error(error):

    app.logger.exception("Unexpected error")

    return jsonify({
        "error": {
            "code": "INTERNAL_SERVER_ERROR",
            "message": "An unexpected error occurred"
        }
    }), 500


# ---------------------------------
# Run Application
# ---------------------------------

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=config.PORT,
        debug=True
    )
