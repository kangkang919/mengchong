"""Gunicorn 生产入口。

启动：gunicorn -w 4 -b 0.0.0.0:5000 server.wsgi:app
"""
from server.app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
