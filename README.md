# Course App

A Flask app to add, edit and delete courses, with course recommendations for a keyword.

Recommendations use OpenAI when an API key is set, and fall back to keyword matching otherwise.

**Stack:** Flask, Flask-SQLAlchemy, SQLite

## Run it
```bash
pip install -r requirements.txt
python app.py
```
Optional: add `OPENAI_API_KEY=your_key_here` to a `.env` file.
