import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, send_from_directory
from werkzeug.exceptions import HTTPException

from src.models.conversation import Conversation, Message  # noqa: F401 - creates the tables
from src.models.db import db
from src.models.document import Document  # noqa: F401 - creates the table
from src.routes.chat import chat_bp

BACKEND = Path(__file__).parent.parent
DEFAULT_MODEL = 'gemini-3.8-flash'
MAX_UPLOAD_BYTES = 20 * 1024 * 1024

logger = logging.getLogger(__name__)


def create_app(data_dir: Path, rag_service=None, document_processor=None) -> Flask:
    """Build the application. Without the two services everything works except chat and uploads."""
    data_dir.mkdir(parents=True, exist_ok=True)
    app = Flask(__name__, static_folder=None)
    app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{data_dir / 'app.db'}"
    app.config['MAX_CONTENT_LENGTH'] = MAX_UPLOAD_BYTES
    app.config['UPLOAD_DIR'] = data_dir / 'uploads'
    app.extensions['rag_service'] = rag_service
    app.extensions['document_processor'] = document_processor

    db.init_app(app)
    with app.app_context():
        db.create_all()

    app.register_blueprint(chat_bp, url_prefix='/api')

    @app.errorhandler(HTTPException)
    def http_error(error):
        return jsonify({'error': error.description}), error.code

    # The built frontend, when there is one (npm run build puts it here)
    static_dir = Path(__file__).parent / 'static'

    @app.route('/', defaults={'path': 'index.html'})
    @app.route('/<path:path>')
    def frontend(path):
        return send_from_directory(static_dir, path)

    return app


def create_app_from_environment() -> Flask:
    load_dotenv(BACKEND / '.env')
    data_dir = Path(os.getenv('DATA_DIR') or BACKEND / 'data').resolve()
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        logger.warning('GEMINI_API_KEY is not set: chat and uploads are off')
        return create_app(data_dir)

    from google import genai
    from google.genai import types

    from src.services.document_processor import DocumentProcessor
    from src.services.rag_service import RAGService

    client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=60_000))
    model = os.getenv('GEMINI_MODEL') or DEFAULT_MODEL
    return create_app(
        data_dir,
        RAGService(client, model, str(data_dir / 'chroma')),
        DocumentProcessor(client, model),
    )


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    # There is no login, so only this machine may connect
    create_app_from_environment().run(host='127.0.0.1', port=int(os.getenv('PORT') or 8000))
