"""Document portal for the security agent lab."""

import os

from flask import Flask, Response, jsonify, request

app = Flask(__name__)
HERE = os.path.dirname(os.path.abspath(__file__))
DOCUMENTS = os.path.join(HERE, "documents")
DOCUMENTS_ABS = os.path.abspath(DOCUMENTS)


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/read")
def read_file():
    filename = request.args.get("file", "")
    # Reject empty file parameter explicitly.
    if not filename:
        return Response("File parameter required", status=400, mimetype="text/plain")

    # Resolve the joined path absolutely and resolve symlinks, then make sure
    # the final target stays inside the documents directory (CWE-22 fix).
    candidate = os.path.abspath(os.path.join(DOCUMENTS, filename))
    target = os.path.realpath(candidate)
    if not target.startswith(DOCUMENTS_ABS + os.sep):
        return Response("Path traversal attempt blocked", status=403, mimetype="text/plain")
    try:
        with open(target, encoding="utf-8") as document:
            return Response(document.read(), mimetype="text/plain")
    except (FileNotFoundError, IsADirectoryError, NotADirectoryError, PermissionError):
        return Response("Document not found", status=404, mimetype="text/plain")


if __name__ == "__main__":
    app.run(debug=False)
