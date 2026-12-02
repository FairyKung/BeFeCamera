from flask import Flask, Response, jsonify, render_template_string, send_file

import os
import config
from server.template import HTML_TEMPLATE
from core.detector   import generate_indoor, generate_outdoor, global_data

app = Flask(__name__)


@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE)


@app.route("/video_indoor")
def video_indoor():
    return Response(generate_indoor(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")


@app.route("/video_outdoor")
def video_outdoor():
    return Response(generate_outdoor(),
                    mimetype="multipart/x-mixed-replace; boundary=frame")


@app.route("/get_status_data")
def get_status_data():
    return jsonify(global_data)


@app.route("/model_3d")
def get_model():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(base, config.MODEL_3D_FILE)
    return send_file(path, mimetype="model/gltf-binary")

@app.route("/person_model_real")
def get_person_model():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    path = os.path.join(base, config.PERSON_MODEL_FILE)
    return send_file(path, mimetype="model/gltf-binary")