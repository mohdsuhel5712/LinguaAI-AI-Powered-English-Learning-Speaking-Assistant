# LinguaAI – AI-Powered English Learning & Speaking Assistant

An intelligent, interactive English learning platform designed to help learners improve their English communication skills through AI-powered lessons, reading practice, speaking exercises, and real-time conversations.

## 🚀 About the Project

**LinguaAI** is an AI-powered English Learning Agent that acts as a personalized English tutor and speaking partner.

The platform helps learners improve their English step by step through interactive learning modules, AI-generated responses, grammar corrections, vocabulary suggestions, and voice-based communication.

It uses the Groq API as its primary AI provider and integrates Hugging Face models as a local fallback for AI response generation.

## ✨ Key Features

### 1. AI Learning Module
- Topic-wise English learning.
- Grammar and vocabulary practice.
- Sentence formation exercises.
- Interactive learning activities.

### 2. AI Reading Module
- English reading practice.
- Vocabulary understanding.
- Reading comprehension exercises.
- Question-and-answer practice.

### 3. AI Speaking Module
- Voice-based English practice.
- Speech-to-text integration.
- Speaking exercises.
- Pronunciation and communication improvement.

### 4. AI English Speaking Partner
- Interactive AI-powered conversations.
- Context-aware responses.
- Grammar and sentence corrections.
- Vocabulary recommendations.
- Follow-up questions for continuous practice.
- Voice interaction using browser speech technologies.

## 🧠 AI Learning Brain

LinguaAI includes a centralized AI Learning Brain designed to provide personalized English learning assistance.

Its responsibilities include:

- Understanding learner messages and conversation context.
- Generating appropriate responses based on the learner's level.
- Identifying grammar and sentence formation mistakes.
- Suggesting better vocabulary.
- Encouraging continuous communication practice.

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Backend | Python, Flask |
| Frontend | HTML, CSS, JavaScript, Bootstrap |
| AI Integration | Groq API |
| AI Models | Hugging Face Transformers, DistilGPT-2 |
| NLP | Natural Language Processing |
| Speech Recognition | Web Speech API |
| Text-to-Speech | Browser SpeechSynthesis API |
| Model Storage | Local Hugging Face Model |

## 🏗️ Project Architecture

```text
LinguaAI/
│
├── app.py
├── config.py
├── requirements.txt
│
├── model/
│   ├── ai_brain.py
│   ├── chatbot.py
│   ├── tokenizer.py
│   └── train.py
│
├── speech/
│   ├── speech_to_text.py
│   └── text_to_speech.py
│
├── data/
│   └── conversation.json
│
├── templates/
│   └── index.html
│
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── app.js
│   └── images/
│
└── models/
    └── saved_model_v2/
```

## ⚙️ Installation & Setup

### Prerequisites
- Python 3.10 or above
- Git
- Groq API key

### Step 1: Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Navigate to the Project

```bash
cd english_ai_agent
```

### Step 3: Create a Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate the Environment

**Windows:**

```powershell
venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Configure the Groq API Key

Set your API key as an environment variable.

**Windows PowerShell:**

```powershell
[Environment]::SetEnvironmentVariable(
    "GROQ_API_KEY",
    "YOUR_GROQ_API_KEY",
    "User"
)
```

Restart PowerShell after setting the variable.

### Step 7: Run the Application

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

## 🔐 Security

- API keys are stored using environment variables.
- Sensitive credentials should never be committed to GitHub.
- A `.gitignore` file should exclude environment files and unnecessary local model artifacts.

## 🔮 Future Enhancements

- Personalized learner profiles.
- Automatic English proficiency assessment.
- Adaptive learning paths based on learner performance.
- Persistent learning progress and analytics.
- Advanced pronunciation evaluation.
- More interactive grammar and reading exercises.
- Improved AI-powered voice conversations.
- Deployment with a production-ready architecture.

## 🎯 Project Objective

The main objective of LinguaAI is to make English learning more accessible, interactive, and personalized by combining Artificial Intelligence, Natural Language Processing, and Speech Technologies.

## 👨‍💻 Developer

**Mohd Suhel**

B.Tech – Information Technology

Interested in Python Development, Artificial Intelligence, Machine Learning, and AI Agents.

---

⭐ If you find this project interesting, consider giving it a star on GitHub!

**Note:** LinguaAI is an ongoing development project. Some modules and future enhancements are still under development.