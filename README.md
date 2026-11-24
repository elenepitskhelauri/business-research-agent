# Business Research Agent

A free, locally powered AI application built using Python, Streamlit, and Ollama.

## Features
- Research companies using publicly accessible websites
- Generate business summaries and customer profiles
- Suggest three business growth opportunities
- Identify unverified claims
- Export research reports as PDFs

## Technologies
- Python
- Streamlit
- Ollama (Llama 3.2)
- BeautifulSoup
- ReportLab

## How to Run
1. Install Python and Ollama.
2. Download the repository.
3. Install dependencies: `pip install -r requirements.txt`
4. Download the AI model: `ollama pull llama3.2`
5. Start the application: `streamlit run app.py`
6. Open `http://localhost:8501`.

No paid AI API key required.

## Limitations
The application requires a locally running Ollama model and an internet connection for web research. Generated claims and citations should be verified before use.