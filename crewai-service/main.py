import os
import redis
import json
import time
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process
from crewai.tools import tool
import logging

logging.basicConfig(level=logging.DEBUG)

load_dotenv()

# Connect to Redis
rport = os.getenv('REDIS_PORT', 6379)
rhost = os.getenv('REDIS_HOST', 'redis')
logging.info(f"Connecting to Redis at {rhost}:{rport}")
r = redis.Redis(host=rhost, port=rport, decode_responses=True)

@tool("MetaGPT_Distributed_Tool")
def metagpt_distributed_tool(requirement: str) -> str:
    """Sends a development requirement to the MetaGPT service via Redis."""
    task_id = f"dev_{int(time.time())}"
    payload = {"task_id": task_id, "requirement": requirement}
    logging.info(f"Sending payload {payload} to MetaGPT service.")

    # Push task to the dev queue
    r.rpush("dev_tasks", json.dumps(payload))
    
    # Poll for completion (Simple implementation for demo)
    logging.info(f"Waiting for MetaGPT task {task_id}...")
    while True:
        result = r.get(f"result:{task_id}")
        if result:
            return result
        time.sleep(2)

@tool("OpenHands_Distributed_Tool")
def openhands_distributed_tool(workspace_path: str) -> str:
    """Sends a deployment task to the OpenHands service via Redis."""
    task_id = f"ops_{int(time.time())}"
    payload = {"task_id": task_id, "workspace_path": workspace_path}
    logging.info(f"Sending payload {payload} to openhands service.")
    
    r.rpush("ops_tasks", json.dumps(payload))
    
    print(f"Waiting for OpenHands task {task_id}...")
    while True:
        result = r.get(f"result:{task_id}")
        if result:
            return result
        time.sleep(2)

# --- Agent Definitions ---
manager = Agent(
    role='Technical Product Manager',
    goal='Translate user requirements into tested code via MetaGPT.',
    backstory="You manage a remote MetaGPT service to ensure code is written and tested.",
    tools=[metagpt_distributed_tool],
    verbose=True
)

ops_engineer = Agent(
    role='Cloud Ops Specialist',
    goal='Deploy verified artifacts to AWS via remote OpenHands service.',
    backstory="You coordinate with the OpenHands worker to provision AWS resources.",
    tools=[openhands_distributed_tool],
    verbose=True
)

# --- Task Definitions ---
dev_task = Task(
    description="Build a Python script that scrapes financial data. Requirements: {user_input}.",
    expected_output="Path to the workspace containing tested source code.",
    agent=manager
)

deploy_task = Task(
    description="Deploy the code in the provided workspace to AWS Lambda.",
    expected_output="AWS Lambda ARN confirmation.",
    agent=ops_engineer,
    context=[dev_task]
)

fin_system_crew = Crew(
    agents=[manager, ops_engineer],
    tasks=[dev_task, deploy_task],
    process=Process.sequential
)

if __name__ == "__main__":
    user_req = "A Python script to fetch BTC prices and save to S3"
    result = fin_system_crew.kickoff(inputs={'user_input': user_req})
    print("\nFINAL REPORT:\n", result)