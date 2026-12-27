# 🚀 [Tips Hindawi](https://www.tipshindawi.com/) Challenge (June–July) 2026

> 🏆 This repository is my official submission for the [ **Tips Hindawi** ](https://www.tipshindawi.com/) **Challenge (June–July) 2026**.

## 👤 Participant

| Field            | Value                                |
| ---------------- | ------------------------------------ |
| Full Name        | Hana Alaa Eldin Elfar                |
| Project Name     | Sawtak AI – Voice Notes Intelligence |
| GitHub Username  | Hana-Alaa03                          |
| Challenge Batch  | June–July 2026                       |
| Training Program | Large Language Models (LLMs) Program |
| Organization     | [**Edrak for Ai**](https://edrak4ai.com/en)                         |

---

# 📖 Project Overview

Sawtak AI is an AI-powered voice note management system that transforms Egyptian Arabic voice messages, including English code-switching, into structured and searchable information using Speech Recognition, NLP, and Retrieval-Augmented Generation (RAG).

It helps users organize voice messages, extract important information, and ask questions about their previous conversations without having to replay long recordings.



### What Can Sawtak AI Do?

Instead of replaying long recordings, users can:
- Transcribe voice messages into text.
- Generate structured summaries.
- Extract key points, decisions, action items, deadlines, and important numbers.
- Ask questions and retrieve answers grounded in previous conversations.

# ✨ Features

*Speech-to-Text*
- Transcribes Egyptian Arabic voice messages using Jais ASR.
- Supports multiple audio formats.
- Processes long recordings using chunking and overlapping segments.

*Intelligent Summarization*
- Generates structured summaries from voice transcripts.
- Extracts key points, decisions, and action items.

*Hybrid RAG-Based Question Answering*
- Allows users to ask natural-language questions about previous voice messages.
- Generates answers grounded in retrieved conversation context.

*Chat Organization*
- Organizes conversations into separate chats.
- Supports searching and retrieving information from previous messages.



---

# 🛠️ Technologies Used

| Category | Technologies |
| :--- | :--- |
| Programming Language | Python |
| Frontend | Streamlit |
| Backend APIs | FastAPI |
| Speech Recognition | Jais-ASR |
| LLM Summarization | Google Gemini |
| RAG Generation | Qwen3-4B-Instruct-2507 |
| Embeddings | multilingual-e5-small |
| Vector Search | FAISS |
| Database | SQLite |
| Data Validation | Pydantic |
| API Communication | REST APIs |
| Deployment & Tunneling | Kaggle, Google Colab, ngrok |


---

# ⚙️ Installation

## 1. Clone the repository

```bash
git clone https://github.com/Hana-Alaa03/Sawtak-AI.git
cd Sawtak-AI
```

## 2. Create a virtual environment

### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

## 3. Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Configure environment variables

Create a `.env` file in the project root:

```env
# Jais-ASR API on Kaggle
SAWTAK_ASR_URL=https://your-asr-ngrok-url.ngrok-free.app
SAWTAK_API_KEY=your_asr_api_key

# Gemini summarization
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-4-hydrogen

# Hybrid RAG API on Google Colab
RAG_API_URL=https://your-rag-ngrok-url.ngrok-free.app
RAG_API_KEY=your_rag_api_key
```

Replace every placeholder with the actual URL or API key.

> Never commit `.env`, API keys, or credentials to GitHub.

## 5. External API Setup

Sawtak AI uses two externally hosted API services:

**Jais ASR – Kaggle**
1. Upload the ASR notebook to Kaggle.
2. Enable a GPU accelerator.
3. Configure the required Kaggle secrets (`NGROK_TOKEN` and `API_KEY`).
4. Run the notebook and copy the generated ngrok URL into `SAWTAK_ASR_URL`.

**Hybrid RAG – Google Colab**
1. Open the RAG notebook in Google Colab.
2. Enable a GPU runtime.
3. Configure the required API credentials and ngrok token.
4. Run the notebook and copy the generated ngrok URL into `RAG_API_URL`.

Make sure both API services are running before launching the Streamlit application.

## 6. Run the application

```bash
streamlit run app.py
```

---

# 🚀 Usage
- Launch the Streamlit application.
- Create a separate chat for a conversation or contact.
- Upload an audio voice message.
- Let Sawtak AI transcribe the audio.
- Generate a structured summary to identify important information.
- Open the chat's AI assistant and ask questions about previous messages.

---

# 📸 Demo

Screenshots and a demonstration video will be added soon.
---

# 📈 Results

Sawtak AI integrates Speech Recognition, structured summarization, and Hybrid RAG into a unified voice note management workflow.

Key outcomes include:

- Transcription of Egyptian Arabic voice messages.
- Extraction of structured information from long conversations.
- Hybrid retrieval using semantic and keyword-based search.
- Context-aware question answering with supporting evidence.
- Chat-level data isolation to maintain conversation privacy.

The system has been tested with Egyptian Arabic transcripts containing English technical terms and conversational expressions.



---

# 🔮 Future Improvements

- Integrate directly with WhatsApp and Telegram.
- Improve evidence relevance and answer accuracy.
- Add more advanced retrieval and reranking techniques.
- Support additional Arabic dialects and languages.
- Introduce voice-based question answering.
- Improve scalability and deployment for multiple users.


---

# 📚 About the Challenge

This project was developed as part of the [**Tips Hindawi**](https://www.tipshindawi.com/) **Challenge (June–July) 2026**.

[Tips Hindawi](https://www.tipshindawi.com/) is the internships department of [**Edrak for Ai**](https://edrak4ai.com/en), and the challenge encourages participants to build real-world projects, apply practical skills, and showcase their work through GitHub.

For more information about the challenge, training programs, and upcoming batches, visit the official [Tips Hindawi](https://www.tipshindawi.com/) website.

---

# 📄 License

This project is shared for educational and portfolio purposes.
