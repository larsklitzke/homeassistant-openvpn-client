import os
import sys

from flask import Flask, request, render_template, jsonify
from werkzeug.utils import secure_filename

application = Flask(__name__, template_folder=os.path.abspath(
    os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend')))


# upload files to the persistent storage within the docker container this application will run in
application.config['UPLOAD_FOLDER'] = '/data/'

_FILES = [
    'ca.crt',
    'client.crt',
    'client.key',
    'ta.key'
]
_OVPN = 'client.ovpn'


@application.route('/', methods=['GET', 'POST'])
def root():
    return render_template('index.html')


@application.route('/ca_crt/', methods=['POST'])
@application.route('/client_cert/', methods=['POST'])
@application.route('/client_key/', methods=['POST'])
@application.route('/ta_key/', methods=['POST'])
@application.route('/upload/', methods=['POST'])
def upload():
    if request.method == 'POST':
        # Check for .ovpn file first
        if _OVPN in request.files:
            ovpn_file = request.files.get(_OVPN)
            filename = os.path.join(application.config['UPLOAD_FOLDER'], secure_filename(ovpn_file.filename))
            print(f"Save .ovpn file {ovpn_file.filename} into {filename}")
            ovpn_file.save(filename)
            return jsonify({'message': f'.ovpn file {ovpn_file.filename} saved'}), 200

        # Otherwise, check for individual cert/key files
        saved_files = []
        for f in _FILES:
            if f in request.files:
                file = request.files.get(f)
                filename = os.path.join(application.config['UPLOAD_FOLDER'], secure_filename(file.filename))
                print(f"Save file {file.filename} into {filename}")
                file.save(filename)
                saved_files.append(file.filename)

        if not saved_files and request.files:
            return jsonify({'message': 'No supported file uploaded'}), 204

        return jsonify({'message': f'Files saved: {", ".join(saved_files)}'}), 200


# Helper function to check if .ovpn file exists
def ovpn_file_exists():
    ovpn_path = os.path.join(application.config['UPLOAD_FOLDER'], _OVPN)
    return os.path.isfile(ovpn_path)


def run():
    application.run()

