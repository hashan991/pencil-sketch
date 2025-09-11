from flask import Flask, request, jsonify
import os
import cv2
import uuid
from flask import render_template  # make sure this is imported!

from werkzeug.utils import secure_filename
from sketch_utils import convert_to_sketch

app = Flask(__name__)

# ---- Absolute paths + ensure folders exist ----
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
SKETCH_FOLDER = os.path.join(BASE_DIR, 'static')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(SKETCH_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['SKETCH_FOLDER'] = SKETCH_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/upload', methods=['POST'])
def upload_image():
    if 'image' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['image']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename.lower())
        saved_filename = f"{str(uuid.uuid4())[:8]}_{filename}"
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], saved_filename)

        print(f"[INFO] Saving uploaded image to: {file_path}")
        file.save(file_path)

        # quick sanity check
        if not os.path.exists(file_path) or os.path.getsize(file_path) == 0:
            return jsonify({'error': 'Upload failed (file missing or empty).'}), 500

        sketch = convert_to_sketch(file_path)
        if sketch is None:
            return jsonify({'error': 'Failed to convert image to sketch.'}), 500

        sketch_filename = f"sketch_{saved_filename}"
        sketch_path = os.path.join(app.config['SKETCH_FOLDER'], sketch_filename)
        print(f"[INFO] Saving sketch image to: {sketch_path}")
        cv2.imwrite(sketch_path, sketch)

        return jsonify({
            'message': 'Sketch created successfully!',
            'sketch_url': f"/static/{sketch_filename}"
        })

    return jsonify({'error': 'Invalid file type. Only PNG, JPG, JPEG allowed.'}), 400


@app.route('/')
def home():
    return render_template("index.html")

if __name__ == '__main__':
    app.run(debug=True)
