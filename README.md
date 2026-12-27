# RAG Chatbot

Upload your documents and ask questions about them. The app finds the passages that fit a question and lets Google Gemini write the answer from them. Flask and ChromaDB behind, React in front, all on your own machine.

![A chat about an uploaded handbook: two answers from the document, and one question it does not cover](docs/chat.png)

*The running app with an invented handbook. The answers in this picture come from a stand-in for Gemini with fixed text; the upload and the search are real.*

> **Status:** a learning project from July 2025, repaired and tested in December 2026. It is a single-user app for your own computer, not a service.

## What works

- **Documents**: PDF, DOCX, TXT and pictures (JPG, PNG, GIF, BMP, WebP), up to 20 MB each. Pictures are described by Gemini, and the description is searched.
- **Search by meaning**: a document is cut into overlapping passages of about 1,000 letters. Each passage becomes a vector with `all-MiniLM-L6-v2`, which runs on your machine, and is stored in ChromaDB. The five nearest passages go to Gemini with the question.
- **Conversations** are kept in SQLite. The last five messages go along, so follow-up questions work.
- **Deleting a document** removes the file, its text and its vectors.

## What it is not

- **There is no login.** Whoever reaches the port reads everything, so it listens on `127.0.0.1` only.
- **The page does not show the sources.** The API returns the passages behind each answer as `relevant_documents`; the page does not display them yet.
- **Scanned PDFs** hold pictures and no text, so the upload is refused. Upload the pages as images instead.
- **`all-MiniLM-L6-v2` was trained on English.** Other languages are found less well.
- **No measured quality**: there is no evaluation set and no accuracy figure.

## Run it

You need Python 3.11 or newer, Node.js 20 or newer, and a [Gemini API key](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/AliTahaEng/AI-Chatbot-System-with-RAG.git
cd AI-Chatbot-System-with-RAG

cd frontend
npm ci
npm run build                  # Flask serves the page from here

cd ../backend
cp .env.example .env           # put your key in it
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m src.main
```

Open http://localhost:8000. The first upload downloads the embedding model (80 MB) to `~/.cache/chroma`.

Everything you upload stays in `backend/data/`, which git ignores. The question, the passages found for it and the pictures are sent to Google.

To work on the page, run `npm run dev` in `frontend/` beside the backend and open http://localhost:5173.

### Tests

```bash
cd backend
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest

cd ../frontend && npm run lint
```

No key and no network needed. The tests drive the real API with a real ChromaDB and SQLite; only Gemini and the embedding model are replaced. They upload each kind of file, check that the right passage reaches the prompt whole, that a failed answer or a broken file leaves nothing behind, and that wrong input is refused. The page itself has no tests.

## API

| Request | What it does |
|---|---|
| `GET`, `POST /api/conversations` | list, create |
| `GET`, `DELETE /api/conversations/<id>` | read with its messages, delete |
| `POST /api/conversations/<id>/messages` | ask: `{"message": "..."}` returns the answer and the passages |
| `GET`, `POST /api/documents` | list, upload (form field `file`) |
| `DELETE /api/documents/<id>` | delete |
| `GET /api/stats` | counts |

Errors come back as `{"error": "..."}` with a fitting status.

## License

[MIT](LICENSE)
