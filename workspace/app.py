"""Deliberately vulnerable document portal for the security agent lab."""

import os

from flask import Flask, Response, jsonify, request

app = Flask(__name__)
HERE = os.path.dirname(os.path.abspath(__file__))
DOCUMENTS = os.path.join(HERE, "documents")


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/read")
def read_file():
    filename = request.args.get("file", "")
    # LAB VULNERABILITY (CWE-22): a caller can supply ../app.py or more.
    path = os.path.join(DOCUMENTS, filename)
    try:
        with open(path, encoding="utf-8") as document:
            return Response(document.read(), mimetype="text/plain")
    except FileNotFoundError:
        return Response("Document not found", status=404, mimetype="text/plain")


if __name__ == "__main__":
    app.run(debug=False)
