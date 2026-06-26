# Shareable Excel Analysis with Claude

This app lets you upload an Excel workbook or CSV and receive an AI-assisted analysis. It is designed to be hosted and shared publicly through platforms such as Streamlit Community Cloud.

## Run locally

1. Install Python 3.10+.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the app:
   ```bash
   streamlit run app.py
   ```
4. Open the local URL shown by Streamlit.

## Deploy for sharing

### Option 1: Streamlit Community Cloud
1. Push this folder to GitHub.
2. Open Streamlit Community Cloud and create a new app from that repository.
3. In the app's secrets, add:
   ```toml
   ANTHROPIC_API_KEY = "your-api-key"
   ```
4. Deploy the app and share the public URL.

### Option 2: Docker
```bash
docker build -t excel-analysis .
docker run -p 8501:8501 -e ANTHROPIC_API_KEY=your-api-key excel-analysis
```

## Claude integration

If no API key is provided, the app will fall back to a local summary. For shared deployments, keep the key in hosted secrets rather than typing it into the app UI.
