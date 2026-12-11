from flask import jsonify

from services.health import status


def health_check():
    return jsonify(status()), 200
