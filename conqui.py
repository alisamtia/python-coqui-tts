# Very Realistic and Best but also fast
from TTS.api import TTS
import torch
from flask import Flask,jsonify,request
from flask_cors import CORS
from threading import Thread
import os
import time
import secrets

print("Torch + TTS imported!");
MAX_TEXT_LIMIT=5000;

app=Flask(__name__);

tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2")
print("Model Loaded!");

device = "cuda" if torch.cuda.is_available() else "cpu"

# Check if CUDA is available
print("CUDA available:", torch.cuda.is_available())
tts=tts.to(device)
speakers = [str(speaker) for speaker in tts.speakers]
current_requests = {}

def generate_tts(text, speaker, filePath,request_id):
    print("TTS generation started")
    tts.tts_to_file(text=text, speaker=speaker, language="en", file_path=filePath)
    current_requests[request_id]["status"] = "success"
    current_requests[request_id]["filePath"] = filePath
    print("TTS generation finished!")

@app.route("/speakers", methods=['GET'])
def index():
    try:
        return jsonify(speakers)
    except Exception as e:
        return jsonify({"error": str(e)})
    
@app.route('/process', methods=['POST'])
def handle_speaker_text():
    if request.method == 'POST':
        data = request.get_json() 
        print(data)

        if data['speaker'] in speakers and data['text'].strip() and len(data['text']) > MAX_TEXT_LIMIT:
            request_id = secrets.token_hex(8)  # generates a random 16-character hex ID
            filename = f"tts_{request_id}.wav"
            Thread(target=generate_tts, args=(data['text'], data['speaker'],filename,request_id)).start()
            current_requests[request_id] = {"status": "processing"}
            return jsonify({"status": "processing", "message": "Your request is being proccessed!", "request_id": request_id})
        else:
            return jsonify({"status": "error", "message": "No JSON data received"}), 400
        

@app.route('/status/<request_id>', methods=['GET'])
def status(request_id):
    if request_id in current_requests:
        filename = current_requests[request_id].get("filePath")
        if filename and os.path.exists(filename):
            return jsonify({
                "status": "success",
                "filePath": filename
            })
        return jsonify({"status": "processing"})
    else:
        return jsonify({"status": "error"}), 400

CORS(app) # , origins=["http://127.0.0.1:5500"] for strict origin points only
app.run(debug=True, use_reloader=False);