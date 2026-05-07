"""WSGI entry point for production deployment with Gunicorn."""
from src.app import create_app

app = create_app()
server = app.server

if __name__ == "__main__":
    server.run()
