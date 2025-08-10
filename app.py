from flask import Flask, request, render_template_string, redirect, url_for
from google.cloud import vision
import requests, os, tempfile

app = Flask(__name__)

# Map simplified moods to YouTube search queries
MOOD_MAP = {
    'joy': 'happy upbeat music',
    'sorrow': 'sad soothing songs',
    'anger': 'energetic rock songs',
    'surprise': 'fun playful music',
    'neutral': 'calm relaxing instrumental'
}

# You must set this environment variable to your YouTube Data API v3 key
YOUTUBE_API_KEY = os.environ.get('YOUTUBE_API_KEY', '')

HTML = """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width,initial-scale=1" />
  <title>Mood Music Recommender — Single File</title>
  <style>
    body{font-family:Inter,system-ui,Segoe UI,Arial;margin:0;padding:20px;background:#f6f7fb;color:#111}
    .card{max-width:760px;margin:18px auto;padding:22px;background:white;border-radius:12px;box-shadow:0 6px 20px rgba(20,20,60,0.08)}
    h1{margin:0 0 10px;font-size:22px}
    form{margin-top:12px}
    input[type=file]{display:block;margin-bottom:12px}
    button{background:#2563eb;color:#fff;padding:10px 14px;border-radius:8px;border:0;cursor:pointer}
    .songs{margin-top:18px}
    .song{padding:10px;border-radius:8px;border:1px solid #eef2ff;margin-bottom:8px}
    .note{font-size:13px;color:#555;margin-top:10px}
  </style>
</head>
<body>
  <div class="card">
    <h1>Mood-Based Music Recommender</h1>
    <p>Upload a face photo (jpg/png). The server will call Google Vision Face Detection and return a mood-based YouTube playlist.</p>
    <form method="POST" enctype="multipart/form-data">
      <input type="file" name="image" accept="image/*" required />
      <button type="submit">Detect Mood & Recommend</button>
    </form>

    {% if error %}
      <p class="note" style="color:#b91c1c">{{ error }}</p>
    {% endif %}

    {% if emotion %}
      <div class="songs">
        <h3>Detected emotion: {{ emotion }}</h3>
        <div>
          {% for s in songs %}
            <div class="song">
              <a href="{{ s.url }}" target="_blank" rel="noopener">{{ s.title }}</a>
            </div>
          {% endfor %}
        </div>
      </div>
    {% endif %}

    <p class="note">Server needs <code>GOOGLE_APPLICATION_CREDENTIALS</code> env pointing to service account JSON (for Vision API) and <code>YOUTUBE_API_KEY</code> env set. See README.</p>
  </div>
</body>
</html>
"""

def detect_emotion_from_bytes(content_bytes):
    # Create Vision client and call face_detection
    client = vision.ImageAnnotatorClient()
    image = vision.Image(content=content_bytes)
    response = client.face_detection(image=image)
    if response.error.message:
        raise Exception(response.error.message)
    faces = response.face_annotations
    if not faces:
        return 'neutral'
    f = faces[0]
    # Likelihoods are enums; higher number means more likely.
    scores = {
        'joy': f.joy_likelihood,
        'sorrow': f.sorrow_likelihood,
        'anger': f.anger_likelihood,
        'surprise': f.surprise_likelihood
    }
    # Choose the emotion with highest score; if all VERY_UNLIKELY or UNKNOWN choose neutral
    emotion = max(scores, key=scores.get)
    # If the max is VERY_UNLIKELY (0) treat as neutral
    if scores[emotion] == 0:
        return 'neutral'
    return emotion

def youtube_search(query, max_results=6):
    if not YOUTUBE_API_KEY:
        return []
    url = (
        'https://www.googleapis.com/youtube/v3/search'
        '?part=snippet&type=video&maxResults={maxResults}&q={q}&key={key}'
    ).format(maxResults=max_results, q=requests.utils.requote_uri(query), key=YOUTUBE_API_KEY)
    resp = requests.get(url, timeout=10)
    data = resp.json()
    items = data.get('items', [])
    out = []
    for it in items:
        vid = it['id'].get('videoId')
        title = it['snippet'].get('title')
        if vid and title:
            out.append({'title': title, 'url': 'https://www.youtube.com/watch?v='+vid})
    return out

@app.route('/', methods=['GET', 'POST'])
def index():
    error = None
    emotion = None
    songs = []
    if request.method == 'POST':
        file = request.files.get('image')
        if not file:
            error = 'No file uploaded.'
            return render_template_string(HTML, error=error)
        content = file.read()
        try:
            emotion = detect_emotion_from_bytes(content)
        except Exception as e:
            error = 'Vision API error: ' + str(e)
            return render_template_string(HTML, error=error)
        query = MOOD_MAP.get(emotion, MOOD_MAP['neutral'])
        songs = youtube_search(query)
    return render_template_string(HTML, error=error, emotion=emotion, songs=songs)

if __name__ == '__main__':
    # Helpful debug info for local runs; do not use debug True in production.
    print('Starting app. Make sure GOOGLE_APPLICATION_CREDENTIALS and YOUTUBE_API_KEY are set.')
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=True)
