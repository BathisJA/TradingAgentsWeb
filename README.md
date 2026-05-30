# TradingAgents Web App

A standalone, full-stack web application powered by the TradingAgents multi-agent AI framework. This project features a Python FastAPI backend and a Vue.js frontend styled with a playful retro (neobrutalism) light mode.

> **Acknowledgments**: This web application is a frontend and API wrapper built on top of the original [TradingAgents: Multi-Agents LLM Financial Trading Framework](https://github.com/TauricResearch/TradingAgents) by TauricResearch. The core financial analysis and multi-agent reasoning logic belongs entirely to the original authors. Please refer to their repository for more details, or read their paper: [arXiv:2412.20138](https://arxiv.org/abs/2412.20138).

## Architecture

* **Backend (`/backend`)**: A lightweight Python FastAPI server that imports and runs the core TradingAgents logic asynchronously, streaming the state in real-time.
* **Frontend (`/frontend`)**: A modern Vue.js application using Vanilla CSS to deliver a premium, dynamic dashboard interface, complete with PDF exports, live agent progress, and isolation views.

## Prerequisites

* Python 3.10+
* Node.js & npm (for the frontend)
* The original `TradingAgents` repository cloned locally (this backend currently expects to find the module available or in `d:\GitHub\TradingAgents`).

## Setup and Running

You will need to open **two separate terminal windows** to run the frontend and backend simultaneously.

### 1. Start the FastAPI Backend

The backend server is responsible for communicating with the AI agents and returning the analysis reports.

1. Open your first terminal.
2. Navigate to the backend directory:
   ```bash
   cd backend
   ```
3. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Make sure your `.env` file is present in the `TradingAgentsWeb` root directory with your API keys (e.g., `OPENAI_API_KEY`, `DEEPSEEK_API_KEY`).
5. Start the server:
   ```bash
   uvicorn main:app --reload --port 8000
   ```
   *The backend will now be running on `http://localhost:8000`.*

### 2. Start the Vue.js Frontend

The frontend provides the interactive dashboard for you to submit tickers and view real-time streaming reports.

1. Open your second terminal.
2. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```
3. Install the Node modules (if you haven't already):
   ```bash
   npm install
   ```
4. Start the Vite development server:
   ```bash
   npm run dev
   ```
   *Vite will provide a local URL (usually `http://localhost:5173`).*

### 3. Use the App

Open the local Vite URL in your web browser. 
Enter a stock ticker (e.g., `AAPL` for US stocks, or `BBCA.JK` for Indonesian stocks), select your preferred LLM and depth, and click **Generate Report**. The app will poll the backend while the agents debate and eventually display your final markdown report, which you can easily export to PDF!
