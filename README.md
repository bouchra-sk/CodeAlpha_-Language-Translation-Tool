#  Language Translation Tool

A full-stack language translation application built with **FastAPI** and **Streamlit**. The application allows users to translate text between multiple languages using **Google Translate (via deep-translator)** and optionally generate speech audio using **gTTS**.

##  Features

*  Translate text between dozens of supported languages
*  Automatic source language detection
*  Optional text-to-speech (MP3 audio)
*  FastAPI REST API backend
*  Interactive Streamlit frontend
*  Easy copy of translated text
*  Cached language list for improved performance

---

##  Tech Stack

### Backend

* Python
* FastAPI
* deep-translator
* gTTS
* Pydantic
* Uvicorn

### Frontend

* Streamlit
* Requests

---

## Project Structure

```text
Language-Translation-Tool/
│
├── backend/
│   └── main.py
│
├── frontend/
│   └── app.py
│
├── requirements.txt
└── README.md
```

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/Language-Translation-Tool.git
cd Language-Translation-Tool
```

### 2. Create a virtual environment

Windows

```bash
python -m venv .venv
.venv\Scripts\activate
```

Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## ▶️ Running the Application

### Start the FastAPI backend

```bash
uvicorn backend.main:app --reload --port 8000
```

The API will be available at:

```text
http://localhost:8000
```

FastAPI documentation:

```text
http://localhost:8000/docs
```

---

### Start the Streamlit frontend

Open a new terminal and run:

```bash
streamlit run frontend/app.py
```

The application will open automatically in your browser.

---

##  API Endpoints

| Method | Endpoint     | Description                  |
| ------ | ------------ | ---------------------------- |
| GET    | `/`          | API health check             |
| GET    | `/languages` | Retrieve supported languages |
| POST   | `/translate` | Translate text               |
| POST   | `/tts`       | Generate speech audio        |




