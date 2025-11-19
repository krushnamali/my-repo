from flask import Flask, render_template_string, request
import pymysql
import os

app = Flask(__name__)

DB_HOST = os.environ.get("DB_HOST", "10.0.2.179")     # set to your DB private IP
DB_USER = os.environ.get("DB_USER", "webuser")
DB_PASS = os.environ.get("DB_PASS", "StrongPassword123!")
DB_NAME = os.environ.get("DB_NAME", "myappdb")
DB_PORT = int(os.environ.get("DB_PORT", 3306))

def get_conn():
    return pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASS,
                           database=DB_NAME, port=DB_PORT, cursorclass=pymysql.cursors.DictCursor)

@app.route("/")
def index():
    try:
        conn = get_conn()
        with conn.cursor() as cur:
            cur.execute("CREATE TABLE IF NOT EXISTS visits (id INT AUTO_INCREMENT PRIMARY KEY, msg VARCHAR(255), created TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
            conn.commit()
            cur.execute("INSERT INTO visits (msg) VALUES ('Hello from Flask on EC2')")
            conn.commit()
            cur.execute("SELECT id, msg, created FROM visits ORDER BY id DESC LIMIT 10")
            rows = cur.fetchall()
    except Exception as e:
        rows = [{"id":0,"msg":f"DB error: {e}","created":""}]
    finally:
        try:
            conn.close()
        except:
            pass

    html = """
    <html>
      <head><title>Two-Tier Demo</title></head>
      <body>
        <h1>Two-Tier AWS Demo</h1>
        <p>Visitor list (latest 10):</p>
        <ul>
        {% for r in rows %}
          <li>{{r.id}} - {{r.msg}} - {{r.created}}</li>
        {% endfor %}
        </ul>
      </body>
    </html>
    """
    return render_template_string(html, rows=rows)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)