import os
import yt_dlp
from flask import Flask, request, jsonify
import openai


app = Flask(__name__)

# Set your OpenAI API key (you'll set this in Railway as an environment variable)
openai.api_key = os.environ.get("OPENAI_API_KEY")

@app.route('/')
def home():
    return "Server is running!"

@app.route('/transcribe', methods=['POST'])
def transcribe_youtube():
    data = request.json
    youtube_url = data.get('url')

    if not youtube_url:
        return jsonify({"error": "Missing 'url' parameter"}), 400

    try:
        # Download audio from YouTube into memory
        ydl_opts = {
            'format': 'bestaudio/best',
            'quiet': True,
            'outtmpl': '%(id)s.%(ext)s',
            'postprocessors': [{
                'key': 'FFmpegExtractAudio',
                'preferredcodec': 'mp3',
                'preferredquality': '192',
            }]
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(youtube_url, download=True)
            filename = f"{info['id']}.mp3"

        # Feed downloaded MP3 to Whisper
        with open(filename, "rb") as audio_file:
            transcript = openai.audio.transcriptions.create(
                model="whisper-1",
                file=audio_file
            )

        return jsonify({
            "title": info.get('title'),
            "transcript": transcript['text']
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
