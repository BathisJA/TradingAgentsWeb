# TradingAgents Web App

A standalone, full-stack web application powered by the TradingAgents multi-agent AI framework. This project features a Python FastAPI backend and a Vue.js frontend styled with a playful retro (neobrutalism) aesthetic and a high-performance interactive dashboard.

> **Acknowledgments**: This web application is a frontend and API wrapper built on top of the original [TradingAgents: Multi-Agents LLM Financial Trading Framework](https://github.com/TauricResearch/TradingAgents) by TauricResearch. The core financial analysis and multi-agent reasoning logic belongs entirely to the original authors. Please refer to their repository for more details, or read their paper: [arXiv:2412.20138](https://arxiv.org/abs/2412.20138).

## Features

- **Multi-Agent Orchestration**: Visually track the internal debates of your autonomous agents (Fundamentals, Market, Sentiment, News) in real-time.
- **Dynamic AI Provider Integration**: The app automatically detects which API keys you have configured in your `.env` file and populates the UI with available LLM models (e.g. OpenAI, DeepSeek, Anthropic, Gemini, Qwen, xAI).
- **Clean Architecture**: Built following best practices with modular FastAPI routers and Vue 3 Composition API Single-File Components (SFCs).
- **PDF Export**: Instantly download your full multi-agent markdown reports into cleanly formatted PDF documents directly from your browser.
- **Agent Isolation View**: Click on any agent in the Progress Table to isolate and read their specific, unadulterated analysis output.
- **Terminal Console**: A built-in retro terminal window that streams raw tool executions and system logs live from the backend.

## Architecture

* **Backend (`/backend`)**: A modular Python FastAPI server that imports and runs the core TradingAgents graph asynchronously in the background. It exposes RESTful routes via `APIRouter` for provider polling, task initiation, cancellation, and status tracking.
* **Frontend (`/frontend`)**: A modern Vue 3 application built with Vite, split into clean, modular Single-File Components (SFCs).

## Prerequisites

* Python 3.10+
* Node.js & npm (for the frontend)
* The original `TradingAgents` repository cloned and installed locally (this backend currently expects to find the module available or in a parallel directory structure like `d:\GitHub\TradingAgents`).

## Setup and Running

You will need to open **two separate terminal windows** to run the frontend and backend simultaneously.

### 1. Environment Variables

Before starting, copy the provided `.env.example` file to create your own local `.env` file in the root directory:
```bash
cp .env.example .env
```
Fill in the API keys for the providers you wish to use (e.g., `OPENAI_API_KEY`, `DEEPSEEK_API_KEY`). The UI will automatically detect and unlock these models!

### 2. Start the FastAPI Backend

The backend server is responsible for communicating with the AI agents and returning the analysis reports.

1. Open your first terminal and navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Start the server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```
   *The backend will now be running on `http://localhost:8000`.*

### 3. Start the Vue.js Frontend

The frontend provides the interactive dashboard.

1. Open your second terminal and navigate to the frontend directory:
   ```bash
   cd frontend
   ```
2. Install the Node modules:
   ```bash
   npm install
   ```
3. Start the Vite development server:
   ```bash
   npm run dev
   ```
   *Vite will provide a local URL (usually `http://localhost:5173`).*

### 4. Using the App

1. Open the local Vite URL (`http://localhost:5173`) in your web browser. 
2. Enter a stock ticker (e.g., `AAPL` for US stocks, or `BBCA.JK` for Indonesian stocks).
3. Select your unlocked AI provider and preferred LLM model from the dynamic dropdown.
4. Choose your Research Depth and click **Generate Report**. 
5. Watch the live terminal and progress tables as the agents debate, and once completed, click **Download PDF** to export your final investment plan!
