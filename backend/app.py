import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import yt_dlp

app = Flask(__name__)
CORS(app)

# Create a directory to store downloaded videos
DOWNLOAD_DIR = 'downloads'
if not os.path.exists(DOWNLOAD_DIR):
    os.makedirs(DOWNLOAD_DIR)

@app.route('/')
def index():
    return "Video Downloader Backend is running!"

@app.route('/download', methods=['POST'])
def download_video():
    url = request.json.get('url')
    if not url:
        return jsonify({'error': 'URL is required'}), 400

    # Use a try-except block to handle potential errors from yt-dlp
    try:
        # Configure yt-dlp to download the best quality video and audio
        ydl_opts = {
            'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            'outtmpl': os.path.join(DOWNLOAD_DIR, '%(title)s.%(ext)s'),
            'merge_output_format': 'mp4',
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)

        # The filename that yt-dlp creates might have a different extension
        # if the requested format wasn't available. We'll find the actual filename.
        base_name = os.path.splitext(filename)[0]
        # Check for .mp4 or other possible extensions yt-dlp might use
        final_filename = None
        for ext in ['.mp4', '.mkv', '.webm']:
             if os.path.exists(base_name + ext):
                 final_filename = os.path.basename(base_name + ext)
                 break

        if not final_filename:
            return jsonify({'error': 'Could not determine downloaded file name'}), 500


        download_url = f"/downloads/{final_filename}"
        return jsonify({'download_url': download_url, 'title': info.get('title', 'video')})

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/downloads/<path:filename>')
def serve_video(filename):
    return send_from_directory(DOWNLOAD_DIR, filename, as_attachment=True)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
