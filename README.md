# PDF Summarization with PyMuPDF

A workflow script that loads PDF documents locally using PyMuPDF (fitz), parses page texts, and leverages Groq's LLM to generate clear summaries.

## Key Concepts Learned
- **Parsing local PDF files without large heavy toolchains using PyMuPDF**
- **Text post-processing and formatting**
- **LLM summary prompt design**

## File Directory Walkthrough
- **[main.py](main.py)**: Main pipeline script loading local PDF text and calling the LLM summarizer.
- **[prompt.py](prompt.py)**: System prompt templates driving the summary behavior.
- **[llm_client.py](llm_client.py)**: Groq client instantiation wrapper.
- **[requirements.txt](requirements.txt)**: Package dependencies list.

## Prerequisites & Installation
Make sure you have Python installed, then install the required dependencies:
```bash
pip install pymupdf groq python-dotenv
```

## Setup & How to Run
1. Configure your `.env` environment file if needed (e.g. `GROQ_API_KEY`, `HF_API_KEY`).
2. Launch the script using the following command(s):
   ```bash
   python main.py
   ```
