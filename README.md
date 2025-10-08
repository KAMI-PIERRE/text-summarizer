# Text Summarizer App (CPU-friendly)

This small Flask app provides a summarization endpoint using Hugging Face Transformers. It is configured to run on CPU by default using the smaller `sshleifer/distilbart-cnn-12-6` model to keep memory and startup time reasonable.

Quick start (PowerShell)

```powershell
# from project root (d:\PROJECTS\SOD\text-summarizer-app)
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip

# Install CPU-only PyTorch wheel (recommended on Windows):
pip install --index-url https://download.pytorch.org/whl/cpu torch

# Install other dependencies
pip install -r requirements.txt

# Run the app
python app.py
```

Testing endpoints

- Health: http://127.0.0.1:5000/health
- Summarize (POST JSON {"text":"..."}): http://127.0.0.1:5000/summarize

Optional: force a different model (use a smaller model for CPU if you like):

```powershell
$env:MODEL_NAME = "sshleifer/distilbart-cnn-12-6"
python app.py
```

If you run into errors, copy the console output / traceback and paste it here and I'll help debug.
