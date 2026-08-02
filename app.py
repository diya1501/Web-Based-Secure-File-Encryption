from flask import Flask, render_template, request, send_file, jsonify
import os
from werkzeug.utils import secure_filename
import crypto_utils
import base64
import zipfile
import tempfile


app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure folders exist
os.makedirs('uploads', exist_ok=True)
os.makedirs('keys', exist_ok=True)

@app.route('/')
def index():
    """Render main page"""
    return render_template('index.html')


@app.route('/encrypt', methods=['POST'])
def encrypt():
    """Handle file encryption"""
    try:
        # Get uploaded file and algorithm
        file = request.files['file']
        algorithm = request.form['algorithm']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Encrypt file
        encrypted_data, key_data = crypto_utils.encrypt_file(filepath, algorithm)
        
        # Save encrypted file
        encrypted_filename = f"{filename}.enc"
        encrypted_filepath = os.path.join(app.config['UPLOAD_FOLDER'], encrypted_filename)
        with open(encrypted_filepath, 'wb') as f:
            f.write(encrypted_data)
        
        # Save key
        key_filename = f"{filename}.key"
        key_filepath = os.path.join('keys', key_filename)
        
        if algorithm == 'rsa':
            private_key, public_key = key_data
            with open(key_filepath, 'wb') as f:
                f.write(private_key)
        else:
            with open(key_filepath, 'wb') as f:
                f.write(key_data)
        
        # Clean up original file
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'encrypted_file': encrypted_filename,
            'key_file': key_filename,
            'algorithm': algorithm.upper()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/decrypt', methods=['POST'])
def decrypt():
    """Handle file decryption"""
    try:
        # Get uploaded files
        encrypted_file = request.files['encrypted_file']
        key_file = request.files['key_file']
        algorithm = request.form['algorithm']
        
        if encrypted_file.filename == '' or key_file.filename == '':
            return jsonify({'error': 'Missing file(s)'}), 400
        
        # Save files temporarily
        enc_filename = secure_filename(encrypted_file.filename)
        enc_filepath = os.path.join(app.config['UPLOAD_FOLDER'], enc_filename)
        encrypted_file.save(enc_filepath)
        
        key_filename = secure_filename(key_file.filename)
        key_filepath = os.path.join('keys', key_filename)
        key_file.save(key_filepath)
        
        # Read encrypted data and key
        with open(enc_filepath, 'rb') as f:
            encrypted_data = f.read()
        
        with open(key_filepath, 'rb') as f:
            key_data = f.read()
        
        # Decrypt
        decrypted_data = crypto_utils.decrypt_file(encrypted_data, algorithm, key_data)
        
        # Save decrypted file
        original_name = enc_filename.replace('.enc', '')
        decrypted_filename = f"{original_name}_decrypted{os.path.splitext(original_name)[1]}"
        decrypted_filepath = os.path.join(app.config['UPLOAD_FOLDER'], decrypted_filename)
        
        with open(decrypted_filepath, 'wb') as f:
            f.write(decrypted_data)
        
        # Clean up
        os.remove(enc_filepath)
        
        return jsonify({
            'success': True,
            'decrypted_file': decrypted_filename,
            'algorithm': algorithm.upper()
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/download/<filename>')
def download(filename):
    """Download encrypted/decrypted files"""
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    return send_file(filepath, as_attachment=True)


@app.route('/download-key/<filename>')
def download_key(filename):
    """Download key files"""
    filepath = os.path.join('keys', filename)
    return send_file(filepath, as_attachment=True)


if __name__ == '__main__':
    app.run(debug=True, port=5000)