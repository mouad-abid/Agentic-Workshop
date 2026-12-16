"""Document portal for the security agent lab (path traversal patched)."""

import os

from flask import Flask, Response, jsonify, request

app = Flask(__name__)
HERE = os.path.dirname(os.path.abspath(__file__))
DOCUMENTS = os.path.realpath(os.path.join(HERE, "documents"))


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/read")
def read_file():
    filename = request.args.get("file", "")
    # CWE-22 fix: resolve the real path and require it to stay inside the
    # documents directory. Absolute paths, ".." segments, and symlinks that
    # escape the directory all fail this check.
    try:
        requested = os.path.realpath(os.path.join(DOCUMENTS, filename))
    except (OSError, ValueError):
        return Response("Forbidden", status=403, mimetype="text/plain")
    if requested == DOCUMENTS or not requested.startswith(DOCUMENTS + os.sep):
        return Response("Forbidden", status=403, mimetype="text/plain")
    try:
        with open(requested, encoding="utf-8") as document:
            return Response(document.read(), mimetype="text/plain")
    except FileNotFoundError:
        return Response("Document not found", status=404, mimetype="text/plain")
    except OSError:
        return Response("Document not found", status=404, mimetype="text/plain")


if __name__ == "__main__":
    app.run(debug=False)
