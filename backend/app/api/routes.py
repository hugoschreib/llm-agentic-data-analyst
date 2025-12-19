from fastapi import APIRouter, HTTPException, UploadFile, File, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import List, Optional
import os
import shutil
import json
import asyncio
from langchain_core.messages import HumanMessage
from app.agents.graph import create_graph

router = APIRouter()
graph = create_graph()

@router.get("/costs")
async def get_costs_csv():
    file_path = "uploads/costs.csv"
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="Costs file not found.")
    return FileResponse(file_path, media_type='text/csv', filename="costs.csv")

class ChatRequest(BaseModel):
    message: str
    session_id: str
    file_path: Optional[str] = None
    provider: Optional[str] = None

@router.websocket("/ws/chat")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_text()
            request_data = json.loads(data)

            message = request_data.get("message")
            file_path = request_data.get("file_path")
            provider = request_data.get("provider")

            if not message:
                continue

            inputs = {
                "messages": [HumanMessage(content=message)],
                "csv_file_path": file_path,
                "provider": provider
            }

            await websocket.send_json({"type": "status", "content": "Processing started..."})

            final_state = {}
            async for event in graph.astream(inputs):
                for node, state_update in event.items():
                    final_state.update(state_update)

                    if node == "planner":
                        await websocket.send_json({
                            "type": "status", 
                            "content": "Planner has finished creating the strategy."
                        })
                    elif node == "executor":
                        await websocket.send_json({
                            "type": "status", 
                            "content": "Executor has finished running the code."
                        })
                    elif node == "critic":
                        await websocket.send_json({
                            "type": "status", 
                            "content": "Critic is reviewing the results."
                        })
                    elif node == "summary":
                         await websocket.send_json({
                            "type": "status", 
                            "content": "Drafting final response..."
                        })

            if final_state:
                response_payload = {
                    "type": "result",
                    "plan": final_state.get("plan"),
                    "code": final_state.get("python_code"),
                    "result": final_state.get("execution_result"),
                    "suggestions": final_state.get("suggestions"),
                    "token_usage": final_state.get("token_usage"),
                    "critique": final_state.get("critique"),
                    "final_answer": final_state.get("final_answer")
                }
                await websocket.send_json(response_payload)

    except WebSocketDisconnect:
        print("Client disconnected")
    except Exception as e:
        print(f"WebSocket error: {e}")
        await websocket.send_json({"type": "error", "content": str(e)})

@router.post("/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        inputs = {
            "messages": [HumanMessage(content=request.message)],
            "csv_file_path": request.file_path,
            "provider": request.provider
        }

        result = await graph.ainvoke(inputs)

        return {
            "plan": result.get("plan"),
            "code": result.get("python_code"),
            "result": result.get("execution_result"),
            "suggestions": result.get("suggestions"),
            "token_usage": result.get("token_usage"),
            "response": "Analysis complete."
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    upload_dir = "uploads"
    os.makedirs(upload_dir, exist_ok=True)
    file_location = f"{upload_dir}/{file.filename}"

    with open(file_location, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    return {"filename": file.filename, "path": os.path.abspath(file_location)}

@router.post("/suggestions")
async def get_suggestions(request: ChatRequest):
    if not request.file_path or not os.path.exists(request.file_path):
        return {"suggestions": []}

    try:
        import pandas as pd
        df = pd.read_csv(request.file_path, nrows=0)
        columns = df.columns.tolist()

        from app.core.llm_gateway import get_llm_model
        from langchain_core.prompts import ChatPromptTemplate
        from pydantic import BaseModel, Field

        class Suggestions(BaseModel):
            questions: List[str] = Field(description="3 distinct, insightful analysis questions based on the dataset columns")

        llm = get_llm_model(provider=request.provider, agent_name="Suggestions")

        system = """You are a Data Analyst. 
        Given a dataset with the following columns: {columns}.
        Suggest 3 specific, insightful questions a user could ask to analyze this data.
        Return only the questions.
        """

        prompt = ChatPromptTemplate.from_messages([("system", system)])

        try:
            chain = prompt | llm.with_structured_output(Suggestions)
            result = chain.invoke({"columns": ", ".join(columns)})
            return {"suggestions": result.questions}
        except Exception:
            chain = prompt | llm
            result = chain.invoke({"columns": ", ".join(columns)})
            lines = [line.strip().lstrip("- ").lstrip("123. ") for line in result.content.split('\n') if line.strip()]
            return {"suggestions": lines[:3]}

    except Exception as e:
        print(f"Error generating suggestions: {e}")
        return {"suggestions": ["Describe the dataset", "Show basic statistics", "Plot the data distributions"]}
