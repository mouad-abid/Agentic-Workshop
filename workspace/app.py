"""Deliberately vulnerable document portal for the security agent lab."""

import os
from pathlib import Path

from flask import Flask, Response, jsonify, request

app = Flask(__name__)
HERE = os.path.dirname(os.path.abspath(__file__))
DOCUMENTS = Path(HERE) / "documents"


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/read")
def read_file():
    filename = request.args.get("file", "")
    if not filename:
        return Response("No file specified", status=400)
    target = (DOCUMENTS / filename).resolve()
    if not target.is_relative_to(DOCUMENTS.resolve()):
        return Response("Access denied", status=403)
    try:
        with open(target, encoding="utf-8") as document:
            return Response(document.read(), mimetype="text/plain")
    except FileNotFoundError:
        return Response("Document not found", status=404, mimetype="text/plain")


if __name__ == "__main__":
    app.run(debug=False)
