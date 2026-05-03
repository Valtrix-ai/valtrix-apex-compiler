import os
from pathlib import Path

from flask import Flask, jsonify, render_template_string, request

from model import ChatModel

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = Flask(__name__, static_folder=str(STATIC_DIR), static_url_path="/static")
chat_model = ChatModel()

HTML = """
<!doctype html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Ai-Web Futuristik</title>
  <link rel="stylesheet" href="{{ url_for('static', filename='css/style.css') }}" />
</head>
<body>
  <div class="bg-grid"></div>
  <main class="shell">
    <header>
      <h1>AI Web Chatbot</h1>
      <p>Futuristic assistant untuk coding & produktivitas.</p>
    </header>

    <section id="chat-window" class="chat-window"></section>

    <form id="chat-form" class="chat-form">
      <input id="prompt" type="text" placeholder="Tulis pertanyaanmu..." autocomplete="off" required />
      <button type="submit">Kirim</button>
    </form>
  </main>

  <script src="{{ url_for('static', filename='js/app.js') }}"></script>
</body>
</html>
"""


@app.get("/")
def index():
    return render_template_string(HTML)


@app.post("/api/chat")
def chat():
    body = request.get_json(silent=True) or {}
    message = (body.get("message") or "").strip()
    history = body.get("history") or []

    if not message:
        return jsonify({"error": "Pesan tidak boleh kosong."}), 400

    try:
        result = chat_model.reply(message, history)
    except Exception as exc:
        return jsonify({"error": f"Gagal memproses chat: {exc}"}), 500

    return jsonify({"reply": result})


@app.get("/health")
def health():
    return jsonify({"status": "ok", "model": os.getenv("LLM_MODEL", "default")})


if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    app.run(host="0.0.0.0", port=port, debug=False)
