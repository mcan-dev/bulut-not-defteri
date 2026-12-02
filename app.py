import os
import sqlite3
from datetime import datetime, timedelta, timezone

from flask import Flask, jsonify, redirect, render_template_string, request, url_for

app = Flask(__name__)

DB_PATH = os.environ.get("DB_PATH", "notes.db")

TR = timezone(timedelta(hours=3))


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                done INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        cols = [r["name"] for r in conn.execute("PRAGMA table_info(notes)")]
        if "done" not in cols:
            conn.execute("ALTER TABLE notes ADD COLUMN done INTEGER NOT NULL DEFAULT 0")


init_db()


@app.template_filter("tarih")
def tarih(value):
    """Veritabanındaki UTC zamanı Türkiye saatine çevirip gün.ay.yıl saat:dakika yapar."""
    try:
        dt = datetime.strptime(value, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
        return dt.astimezone(TR).strftime("%d.%m.%Y %H:%M")
    except (TypeError, ValueError):
        return value


PAGE = """
<!doctype html>
<html lang="tr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Bulut Not Defteri</title>
  <style>
    :root { --bg:#f5f7fb; --card:#fff; --text:#1f2937; --muted:#6b7280; --line:#e5e7eb;
            --primary:#2563eb; --danger:#dc2626; --ok:#16a34a; }
    @media (prefers-color-scheme: dark) {
      :root { --bg:#0f172a; --card:#1e293b; --text:#e5e7eb; --muted:#94a3b8; --line:#334155; }
    }
    * { box-sizing: border-box; }
    body { font-family: system-ui, sans-serif; background: var(--bg); color: var(--text);
           max-width: 680px; margin: 0 auto; padding: 2rem 1rem; }
    h1 { margin: 0 0 .25rem; }
    .alt { color: var(--muted); margin: 0 0 1.5rem; }
    .sayac { display: flex; gap: .75rem; margin-bottom: 1.25rem; }
    .sayac div { flex: 1; background: var(--card); border: 1px solid var(--line);
                 border-radius: 10px; padding: .75rem; text-align: center; }
    .sayac b { display: block; font-size: 1.5rem; }
    .sayac span { color: var(--muted); font-size: .85rem; }
    form.satir { display: flex; gap: .5rem; margin-bottom: .75rem; }
    input[type=text] { flex: 1; padding: .65rem; border: 1px solid var(--line); border-radius: 8px;
                       font-size: 1rem; background: var(--card); color: var(--text); }
    button { padding: .6rem 1rem; border: 0; border-radius: 8px; background: var(--primary);
             color: #fff; font-size: .95rem; cursor: pointer; }
    button.gri { background: var(--muted); }
    button.sil { background: var(--danger); }
    button.tamam { background: var(--ok); }
    ul { list-style: none; padding: 0; margin: 1rem 0; }
    li { background: var(--card); border: 1px solid var(--line); border-radius: 10px;
         padding: .85rem; margin-bottom: .6rem; }
    li.bitti .metin { text-decoration: line-through; color: var(--muted); }
    .ust { display: flex; justify-content: space-between; align-items: flex-start; gap: 1rem; }
    .metin { font-size: 1.05rem; word-break: break-word; }
    small { color: var(--muted); display: block; margin-top: .25rem; }
    .islemler { display: flex; gap: .4rem; flex-shrink: 0; }
    .islemler button { padding: .35rem .7rem; font-size: .8rem; }
    details { margin-top: .6rem; }
    summary { cursor: pointer; color: var(--primary); font-size: .85rem; }
    details form { margin-top: .5rem; }
    footer { margin-top: 2rem; color: var(--muted); font-size: .85rem; }
    footer a { color: var(--primary); }
  </style>
</head>
<body>
  <h1>Bulut Not Defteri</h1>
  <p class="alt">Flask ile yazıldı, Render üzerinde çalışıyor.</p>

  <div class="sayac">
    <div><b>{{ toplam }}</b><span>Toplam</span></div>
    <div><b>{{ biten }}</b><span>Tamamlanan</span></div>
    <div><b>{{ toplam - biten }}</b><span>Bekleyen</span></div>
  </div>

  <form class="satir" method="post" action="{{ url_for('ekle') }}">
    <input type="text" name="text" placeholder="Yeni not yaz..." maxlength="200" required>
    <button type="submit">Ekle</button>
  </form>

  <form class="satir" method="get" action="{{ url_for('anasayfa') }}">
    <input type="text" name="q" value="{{ q }}" placeholder="Notlarda ara...">
    <button class="gri" type="submit">Ara</button>
    {% if q %}<a href="{{ url_for('anasayfa') }}"><button class="gri" type="button">Temizle</button></a>{% endif %}
  </form>

  {% if notes %}
  <ul>
    {% for n in notes %}
    <li class="{{ 'bitti' if n.done else '' }}">
      <div class="ust">
        <div>
          <div class="metin">{{ n.text }}</div>
          <small>{{ n.created_at|tarih }}</small>
        </div>
        <div class="islemler">
          <form method="post" action="{{ url_for('tamamla', note_id=n.id) }}">
            <button class="tamam" type="submit">{{ 'Geri al' if n.done else 'Bitti' }}</button>
          </form>
          <form method="post" action="{{ url_for('sil', note_id=n.id) }}">
            <button class="sil" type="submit">Sil</button>
          </form>
        </div>
      </div>
      <details>
        <summary>Düzenle</summary>
        <form class="satir" method="post" action="{{ url_for('duzenle', note_id=n.id) }}">
          <input type="text" name="text" value="{{ n.text }}" maxlength="200" required>
          <button type="submit">Kaydet</button>
        </form>
      </details>
    </li>
    {% endfor %}
  </ul>
  {% elif q %}
  <p>"{{ q }}" için sonuç bulunamadı.</p>
  {% else %}
  <p>Henüz not yok. İlk notunu ekle!</p>
  {% endif %}

  <footer>API: <a href="{{ url_for('api_notlar') }}">/api/notlar</a> · Sağlık: <a href="{{ url_for('saglik') }}">/saglik</a></footer>
</body>
</html>
"""


@app.route("/")
def anasayfa():
    q = request.args.get("q", "").strip()
    with get_db() as conn:
        if q:
            notes = conn.execute(
                "SELECT id, text, created_at, done FROM notes WHERE text LIKE ? ORDER BY id DESC",
                (f"%{q}%",),
            ).fetchall()
        else:
            notes = conn.execute(
                "SELECT id, text, created_at, done FROM notes ORDER BY id DESC"
            ).fetchall()
        toplam, biten = conn.execute(
            "SELECT COUNT(*), COALESCE(SUM(done), 0) FROM notes"
        ).fetchone()
    return render_template_string(PAGE, notes=notes, q=q, toplam=toplam, biten=biten)


@app.route("/ekle", methods=["POST"])
def ekle():
    text = request.form.get("text", "").strip()
    if text:
        with get_db() as conn:
            conn.execute("INSERT INTO notes (text) VALUES (?)", (text[:200],))
    return redirect(url_for("anasayfa"))


@app.route("/duzenle/<int:note_id>", methods=["POST"])
def duzenle(note_id):
    text = request.form.get("text", "").strip()
    if text:
        with get_db() as conn:
            conn.execute("UPDATE notes SET text = ? WHERE id = ?", (text[:200], note_id))
    return redirect(url_for("anasayfa"))


@app.route("/tamamla/<int:note_id>", methods=["POST"])
def tamamla(note_id):
    with get_db() as conn:
        conn.execute("UPDATE notes SET done = 1 - done WHERE id = ?", (note_id,))
    return redirect(url_for("anasayfa"))


@app.route("/sil/<int:note_id>", methods=["POST"])
def sil(note_id):
    with get_db() as conn:
        conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    return redirect(url_for("anasayfa"))


@app.route("/api/notlar")
def api_notlar():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, text, created_at, done FROM notes ORDER BY id DESC"
        ).fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/saglik")
def saglik():
    return jsonify(durum="calisiyor")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)