# Autonomous Multimodal Support Triage Agent

A distributed, agentic AI architecture designed to autonomously triage customer support warranty claims involving multimodal data (text + images). 

This Proof of Concept (POC) was built to demonstrate how AI can move beyond passive chatbots into **active operational roles**—handling ingestion, perception, compliance reasoning, and automated backend database execution without human intervention.

---

## 🧠 System Architecture

Instead of a synchronous, monolithic script, this system is engineered as a decoupled, fault-tolerant microservice architecture. 

1. **Input Agent (FastAPI):** A non-blocking ingestion layer that receives multimodal user payloads (text complaints + image uploads).
2. **Task Orchestrator (Redis + Celery):** A distributed message broker and task queue that ensures the web thread never blocks and allows the system to scale horizontally during peak ticket volumes.
3. **Execution Agent (Worker):** A secure backend environment housing a coordinated multi-agent workflow powered by **Gemini 3.1 Flash-Lite**:
   * **Perception Agent:** Extracts objective physical damage metrics from user-uploaded images.
   * **Reasoning Engine:** Cross-references visual facts against company policy to make a triage decision. Outputs a strict decision, a natural language reasoning trace, and a quantitative **Confidence Score** for explainability.
   * **Action Agent (Codex):** Autonomously translates the decision into sanitized SQLite code and executes it within a sandboxed database to update system state.

## 🛠️ Tech Stack

* **Infrastructure:** Docker, Docker Compose (Containerization & Volume Persistence)
* **Backend API:** Python 3.10, FastAPI, Uvicorn
* **Task Queue:** Redis, Celery
* **Database:** SQLite (persisted via local volume mounts)
* **AI Orchestration:** Google Gemini 3.1 Flash-Lite
* **Frontend:** Vanilla HTML/CSS/JS (Asynchronous polling UX)

---

## 🚀 Local Setup & Installation

This project is fully containerized using Docker. To run it locally, ensure you have [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed on your machine.

### 1. Clone the repository
bash:
git clone [https://github.com/YOUR_GITHUB_USERNAME/autonomous-triage-agent.git](https://github.com/YOUR_GITHUB_USERNAME/autonomous-triage-agent.git)
cd autonomous-triage-agent

### 2. Configure Environment Variables
You need a Google Gemini API Key to run the AI agents. You can get a free one from Google AI Studio.
Create a file named .env in the root directory and add your key
Code snippet:
GEMINI_API_KEY=your_api_key_here

### 3. Build and Spin Up the Containers
Run the following command to build the images and start the orchestrated services (API, Redis, and Celery Worker):

Bash:
docker-compose up --build

### 4. Access the Dashboard
Once the terminal logs show that the Uvicorn server and Celery worker are ready, open your web browser and navigate to:
http://localhost:8000

💻 Usage & Testing
On the dashboard, leave the default text or write a mock customer complaint (e.g., "I dropped my phone and the screen cracked.").

Click Choose File and upload an image of a broken device (e.g., a shattered smartphone screen).

Click Process via AI Agents.

The frontend will begin polling the backend asynchronously. Within seconds, the Celery worker will process the multimodal inputs, execute the multi-agent reasoning, and update the database.

The UI will display the final structured JSON payload, including the AI's decision, its reasoning trace, and its confidence score.

=> Verifying State Persistence
Because the architecture utilizes Docker Volume Mounts, the database is persisted to your local host machine. You can verify the AI's autonomous database actions by opening a new terminal tab and querying the SQLite file directly:

Bash:
sqlite3 triage.db "SELECT * FROM tickets;"

🛡️ Error Handling & Resiliency
The Execution Worker is wrapped in a global exception-handling net. If an invalid API key is provided, rate limits are hit, or a file corrupts, the worker catches the exact Python traceback and safely routes it back through the Orchestrator to the UI, ensuring the system fails gracefully and transparently rather than hanging silently.
