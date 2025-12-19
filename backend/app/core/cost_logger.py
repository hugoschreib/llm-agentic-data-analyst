import csv
import os
import time
from typing import Any, Dict, List
from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.outputs import LLMResult

class CostLoggerCallback(BaseCallbackHandler):
    def __init__(self, agent_name: str = "Unknown"):
        self.agent_name = agent_name
        self.start_time = 0
        self.log_file = "uploads/costs.csv"

        if not os.path.exists(self.log_file):
            with open(self.log_file, mode='w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["Timestamp", "Agent", "InferenceTime(ms)", "InputTokens", "OutputTokens", "Model"])

    def on_llm_start(self, serialized: Dict[str, Any], prompts: List[str], **kwargs: Any) -> None:
        self.start_time = time.time()

    def on_llm_end(self, response: LLMResult, **kwargs: Any) -> None:
        end_time = time.time()
        inference_time_ms = round((end_time - self.start_time) * 1000, 2)
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(end_time))

        usage = response.llm_output.get("token_usage", {}) if response.llm_output else {}
        if not usage:
             if response.generations and response.generations[0]:
                 usage = response.generations[0][0].generation_info.get("token_usage", {}) if response.generations[0][0].generation_info else {}

        input_tokens = usage.get("prompt_tokens", 0)
        output_tokens = usage.get("completion_tokens", 0)
        model_name = response.llm_output.get("model_name", "unknown") if response.llm_output else "unknown"

        with open(self.log_file, mode='a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([timestamp, self.agent_name, inference_time_ms, input_tokens, output_tokens, model_name])
