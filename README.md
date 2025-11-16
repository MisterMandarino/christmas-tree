# Christmas Tree Gift Generator

Run locally:
1. Create and activate a virtualenv:
   python -m venv .venv
   source .venv/bin/activate

2. Install requirements:
   pip install -r requirements.txt

3. Set your API key:
   export GENAI_API_KEY="your_key_here"

4. Run:
   python -m uvicorn main:app --reload

Open http://127.0.0.1:8000 in your browser.