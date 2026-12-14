# Python Chatbot with Gemini and Weather Forecast

A Streamlit application with a Gemini chatbot and current weather queries through the Open-Meteo API.

## Configuration

1. Create a virtual environment and install the dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Configure the Google Gemini key using one of these options:

**Streamlit:** create `.streamlit/secrets.toml`:

```toml
GOOGLE_API_KEY = "your-key"
```

**Terminal:** set an environment variable:

```bash
export GOOGLE_API_KEY="your-key"
```

Do not commit the API key.

## Run

```bash
streamlit run app.py
```

## Tests

```bash
python -m unittest discover -s tests -v
```
