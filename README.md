<div align="center">
  <br />
  <img src="https://github.com/lemtos/DataMindAI/blob/main/assets/banner.png" alt="Logo" width="1500" height="1000">
  <br />

  <h1 align="center">DataMind AI</h1>

  <p align="center">
    An intelligent, dynamic, and multimodal RAG system that truly understands your data.
    <br />
    <a href="https://github.com/lemtos/DataMindAI/issues">Report Bug</a>
    ·
    <a href="https://github.com/lemtos/DataMindAI/issues">Request Feature</a>
  </p>
</div>

  <p align="center">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge">
  <img alt="Stars" src="https://img.shields.io/badge/Stars-Hidden-yellow?style=for-the-badge">
  <img alt="Forks" src="https://img.shields.io/badge/Forks-Hidden-green?style=for-the-badge">
  <img alt="Issues" src="https://img.shields.io/badge/Issues-Internal-orange?style=for-the-badge">
</p>

---

## About The Project



**DataMind AI** is a next-generation Retrieval-Augmented Generation (RAG) system designed to interact with complex, multimodal datasets. Unlike traditional RAG models that are limited to text, DataMind can ingest and reason over a variety of data types, including text, and structured data.

It dynamically updates its knowledge base, ensuring that the responses are always relevant and based on the most current information available. Whether you're querying a corporate wiki, analyzing research papers, or building a smart assistant, DataMind provides accurate, context-aware answers.

---

## ✨ Key Features

* **🧠 Multimodal Understanding**: Ingests and processes text,  and other data formats seamlessly.
* **🔄 Dynamic Indexing**: The knowledge base updates in real-time as your source data changes. No more stale information!
* **🚀 Optimized Retrieval**: Utilizes state-of-the-art vector search and retrieval algorithms for speed and accuracy.
* **💬 Conversational AI**: A powerful language model backend (powered by OpenAI) provides natural and context-rich responses.
* **🌐 Modern UI**: Clean, intuitive, and responsive user interface built with modern web technologies.
* **🔧 Extensible Architecture**: Easy to extend and integrate with your existing data sources and workflows.

---

## 🛠️ Tech Stack

This project is built with a powerful and scalable technology stack:

* **Frontend**: React, Node.js
* **Backend**: Python, FastAPI
* **Database**: MongoDB
* **AI/LLM**: OpenAI API
* **Deployment**: Docker (optional)

---

## 🚀 Getting Started

Follow these instructions to get a copy of the project up and running on your local machine for development and testing purposes.

### Prerequisites

Make sure you have the following software installed on your system:

* [Node.js](https://nodejs.org/) (v18.x or later)
* [Python](https://www.python.org/downloads/) (v3.10 or later)
* [MongoDB](https://www.mongodb.com/try/download/community)

### ⚙️ Installation

1.  **Clone the repository:**
    ```sh
    git clone https://github.com/lemtos/DataMindAI.git
    cd DataMindAI
    ```

2.  **Frontend Setup:**
    ```bash
    cd frontend
    npm install
    npm start
    ```
    > The frontend will be running on `http://localhost:3000`.

3.  **Backend Setup:**
    * Navigate to the backend directory.
        ```sh
        cd ../backend
        ```
    * Create a `.env` file and add your environment variables.
        ```env
        MONGO_URI = <your-mongodb-connection-string>
        SECRET_KEY = <your-strong-jwt-secret>
        OPENAI_API_KEY = <your-openai-api-key>
        ```
    * Create and activate a virtual environment.
        ```sh
        # For Windows
        python -m venv venv
        .\venv\Scripts\activate

        # For macOS/Linux
        python3 -m venv venv
        source venv/bin/activate
        ```
    * Install the required Python packages.
        ```sh
        pip install -r requirements.txt
        ```
    * Run the backend server.
        ```sh
        python main.py
        ```
    > The backend API server will be running on `http://localhost:8008`.

4. **Docker Setup:**
    * Navigate to the backend directory.
        ```sh
        cd ../backend
        ```
    * Build the Docker image.
        ```sh
        docker build -t datamind-backend .
        ```
    * Run the Docker container.
        ```sh
        docker run -d -p 8008:8008 --env-file .env --name datamind-backend-container datamind-backend
        ```
    > The backend API server will be running on `http://localhost:8008`.

---

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.

---

## 📧 Contact

Your Name - Krishna Goswami - goswamikrishna549@gmail.com

Project Link: [https://github.com/lemtos/DataMindAI](https://github.com/lemtos/DataMindAI)
