# NeuroDesk AI 🧠💻
**Your Intelligent, Privacy-First Productivity OS**
*(Version 1.0 Beta)*

NeuroDesk AI is a comprehensive, local AI-powered workspace built entirely in Python using CustomTkinter. It leverages the power of local Large Language Models (via Ollama) and advanced OCR to bring premium productivity tools directly to your desktop—without relying on paid APIs or compromising your data privacy.

---

## ✨ Features

- **🔒 100% Local & Private:** All AI processing happens directly on your machine. Your documents, chats, and notes never leave your computer.
- **⚡ Multithreaded Architecture:** Heavy I/O operations (like extracting text from large PDFs or generating AI responses) run seamlessly in the background without freezing the UI.
- **💾 Persistent SQLite Database:** Your AI Chat history, Notes, and Dashboard analytics are saved permanently and reload intelligently on startup.
- **🎨 Premium UI/UX:** Built with a custom, sleek Dark Mode interface using `CustomTkinter`, featuring 60FPS slide-up animations and elegant error-handling popups.
- **📑 Export Capabilities:** Instantly export your AI-generated summaries, OCR results, and notes straight to your local hard drive as `.md` or `.txt` files.

---

## 🛠️ Integrated Modules

1. **AI Chatbot:** A fully conversational AI assistant with streaming text capabilities and memory persistence.
2. **PDF Summarizer:** Upload lengthy documents and instantly generate intelligent bullet-point summaries.
3. **Resume Analyzer:** Extract key skills and information from applicant resumes in seconds.
4. **Notes AI:** A rich text editor with built-in one-click AI summarization and export functionality.
5. **OCR Scanner:** State-of-the-art Optical Character Recognition using `EasyOCR` (with a seamless fallback to `Tesseract`), capable of extracting text from images.
6. **Dynamic Dashboard:** Track your real-time productivity statistics and system health.

---

## 🚀 Getting Started

### Prerequisites

To run NeuroDesk AI, you need a few core components installed on your system:
1. **Python 3.8+**
2. **[Ollama](https://ollama.com/):** For running the local Llama 3 model.
3. **[Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) (For Windows):** Required for the fallback OCR image scanner.

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/yourusername/NeuroDesk_AI.git
   cd NeuroDesk_AI
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   # On Windows:
   .\venv\Scripts\activate
   # On Mac/Linux:
   source venv/bin/activate
   ```

3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   *(Note: Ensure you have packages like `customtkinter`, `pdfplumber`, `pillow`, `pytesseract`, `easyocr`, and `ollama` installed).*

4. **Download the local AI model:**
   Open a separate terminal and run:
   ```bash
   ollama run llama3
   ```

### Running the App

Once Ollama is running in the background, you can launch the application:
```bash
python app.py
```

---

## 🏗️ Built With
* [CustomTkinter](https://github.com/TomSchimansky/CustomTkinter) - Modern UI framework
* [Ollama](https://ollama.com/) - Local LLM Engine
* [SQLite3](https://docs.python.org/3/library/sqlite3.html) - Database persistence
* [pdfplumber](https://github.com/jsvine/pdfplumber) - PDF text extraction
* [EasyOCR](https://github.com/JaidedAI/EasyOCR) & [Tesseract](https://github.com/tesseract-ocr/tesseract) - Optical Character Recognition

---

## 📄 License
This project is licensed under the MIT License - see the LICENSE file for details.
