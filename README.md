# LLM Agentic and Biomedical

## Overall description of the project

The aim of the project is to leverage the power of agentic AI. Meaning we had to implement different design patterns agentic-related.
We chose to create agents for data analysis/visualization.

## Architecture & Technical stack

- We have a backend in python handling all the agentic logic (using langchain and langgraph). Inside we have multiple agents,
especially: Planner/Executor and Critic
- We have a frontend in Next.js (prod-ready) that communicates with the backend using websocket to have real-time notifications about
the state of the agentic workflow.
- Finally, everything is dockerized so running `docker compose up --build` is sufficient to run the project.

## How to run ?

1. Firstly, edit `backend/app/core/config.py` and add your api keys for non-local providers (open router, gemini, mistral). If you wish to use local providers make sure to run ollama or lmstudio on port `1234`.

2. `docker compose build`

3. `docker compose up`

4. Visit `localhost:3000/`

## Demo

https://youtu.be/UqtrCB_29cQ
