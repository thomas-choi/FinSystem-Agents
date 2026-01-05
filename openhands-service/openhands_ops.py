import os
import json
import redis
import time
from dotenv import load_dotenv
from openhands.sdk import LLM, Agent, Conversation, Tool
from openhands.tools.terminal import TerminalTool
from openhands.tools.file_editor import FileEditorTool
import logging

logging.basicConfig(level=logging.DEBUG)

load_dotenv()

rport = os.getenv('REDIS_PORT', 6379)
rhost = os.getenv('REDIS_HOST', 'redis')
logging.info(f"Connecting to Redis at {rhost}:{rport}")
r = redis.Redis(host=rhost, port=rport, decode_responses=True)

def execute_deployment(workspace_path):
    an_api_key = os.getenv("ANTHROPIC_API_KEY")
    an_api_model = os.getenv("ANTHROPIC_API_MODEL", "claude-3-5-sonnet-20240620")
    logging.info(f"Using Anthropic Model: {an_api_model} and API Key Set: {bool(an_api_key)}")
    llm = LLM(model=an_api_model, api_key=an_api_key)
    ops_executor = Agent(llm=llm, tools=[Tool(name=TerminalTool.name), Tool(name=FileEditorTool.name)])
    
    conversation = Conversation(agent=ops_executor, workspace=workspace_path)
    ops_prompt = (
        f"In {workspace_path}: 1. Zip code. 2. Deploy to AWS Lambda 'FinDataScraper'. "
        "3. Return Lambda ARN."
    )
    
    conversation.send_message(ops_prompt)
    conversation.run()
    return f"Deployed successfully in {workspace_path}"

if __name__ == "__main__":
    logging.info("OpenHands Worker started. Listening for tasks...")
    while True:
        task_data = r.blpop("ops_tasks", timeout=0)
        if task_data:
            _, message = task_data
            data = json.loads(message)
            task_id = data['task_id']
            ws_path = data['workspace_path']

            logging.info(f"Executing deployment for {task_id}")
            try:
                status = execute_deployment(ws_path)
                r.setex(f"result:{task_id}", 3600, status)
            except Exception as e:
                r.setex(f"result:{task_id}", 3600, f"Error: {str(e)}")