Project Submission: Autonomous Multimodal Support Triage Agent with Distributed Task Orchestration
Engineer: Suyash Dubey
 Context: Internal Proof of Concept (POC) built at Lydian Digital Solutions

1. Problem Statement
What problem were you trying to solve?
In high-volume customer support environments, manual ticket triage is a significant operational bottleneck. Evaluating warranty claims involving physical damage (e.g., cracked screens, water exposure) requires human agents to manually inspect images, interpret customer descriptions, cross-reference company policies, and update backend systems.
This process is:
Time-consuming and difficult to scale during peak demand
Prone to human error and inconsistent policy enforcement
Operationally expensive due to manual dependency

Why did you choose this problem?
I chose this problem to explore how modern AI systems can move beyond passive assistance (e.g., chatbots) into active operational roles.
Support triage is a high-impact, real-world use case where:
Decisions require multimodal understanding (text + images)
Outcomes must align with structured business policies
Actions must directly affect backend systems
This made it an ideal candidate to demonstrate how agentic AI systems can autonomously handle end-to-end workflows, from perception to execution.

2. Your Approach & Thought Process
How did you break down the problem?
To design a production-grade POC, I structured the system as a decoupled, asynchronous pipeline with clear separation of concerns:
Ingestion Layer:
 Lightweight frontend interface to collect structured text input and image uploads
Routing & Orchestration Layer:
 A non-blocking API that receives requests and delegates processing asynchronously
Asynchronous Processing Layer:
 A background task queue to handle compute-heavy AI workflows without blocking user interactions
Multi-Agent AI Execution Layer:
 A coordinated system of specialized AI agents responsible for perception, reasoning, and action
Data Persistence Layer:
 A transactional database that stores decisions and system outputs

What made your approach unique or different?
Instead of building a synchronous, tightly coupled API pipeline, I engineered a distributed, fault-tolerant system that mirrors real-world cloud architectures.
Key differentiators:
Agentic System Design:
 The system follows an agentic loop of
 perception → reasoning → decision → action, enabling fully autonomous triage without human intervention
Multi-Agent Decomposition:
 Rather than relying on a single monolithic prompt, the system uses specialized agents that pass structured outputs between stages, improving modularity, interpretability, and reliability
Autonomous Backend Execution:
 The AI system does not stop at generating responses—it produces structured, validated database queries that are executed within a controlled environment to update system state
Cloud-Native Simulation via Containerization:
 Using Docker Compose, the system replicates a production-grade microservice architecture (API + worker + message broker) in a local environment, eliminating cold-start issues while preserving scalability principles

3. Tech Stack
Tools, Frameworks, and Platforms Used
Infrastructure:
 Docker, Docker Compose (containerization, service orchestration, volume persistence)
Backend & API Layer:
 Python 3.10, FastAPI, Uvicorn
Message Broker & Task Queue:
 Redis, Celery
Database:
 SQLite (persisted via Docker volume mounts)
Frontend:
 Vanilla HTML, CSS, JavaScript (asynchronous polling-based UI)

Agentic / Automation Tools Involved
Google Gemini 3.1 lite powering a coordinated multi-agent workflow:
Vision Agent:
 Extracts structured visual features from uploaded images (e.g., damage indicators)
Policy Agent:
 Evaluates extracted features against predefined business rules to determine claim validity
Action (Codex) Agent:
 Generates structured, validated SQLite queries that are executed in a sandboxed environment to update the system state

4. Build Explanation
How does your solution work?
A user submits a support ticket with text details and an image via the internal dashboard
The FastAPI backend:
Receives the request
Stores the uploaded image
Dispatches a background task to the Celery queue via Redis
Returns a task_id immediately to the frontend
The frontend enters a non-blocking polling loop, querying the task status endpoint
In the background:
The Celery worker retrieves the task
Executes the multi-agent pipeline:
Vision Agent → extracts visual features
Policy Agent → evaluates compliance
Action Agent → generates structured database queries
The generated queries are validated and executed in a controlled environment, updating the triage database
The final result (decision + reasoning trace) is returned and displayed to the user

Key Features & Workflows
Asynchronous, Non-Blocking UX:
 The frontend remains responsive while heavy AI processing occurs in the background
Distributed Task Orchestration:
 Redis + Celery enable reliable, scalable background execution of agent workflows
Multimodal Decision-Making:
 Combines image understanding with textual reasoning for accurate triage
Autonomous System Actions:
 The system not only decides outcomes but also executes backend updates without human intervention
Explainability Layer:
 Each decision includes a structured reasoning trace, providing transparency into why a claim was approved or rejected
Resilient Error Handling:
 Global exception handling ensures failures (e.g., invalid input, API issues) are surfaced clearly without system crashes
Persistent State via Containers:
 Docker volume mounts ensure database and uploaded assets persist across service restarts

5. Why This Matters
This project demonstrates a shift from traditional AI systems that assist users to systems that act on behalf of users.
From a business perspective, it enables:
Reduced manual workload for support teams
Faster triage and response times
Consistent enforcement of company policies
Improved scalability during high-demand periods
From an engineering perspective, it showcases:
Design of distributed, asynchronous systems
Implementation of agent-based AI workflows
Safe integration of AI into transactional backend operations
Practical application of multimodal AI in real-world pipelines
Most importantly, it highlights how AI can be embedded directly into operational infrastructure—not just as a tool, but as an autonomous decision-making layer.



