import asyncio
import os
import json
import redis
import shutil
from dotenv import load_dotenv
import logging

logging.basicConfig(level=logging.DEBUG)

load_dotenv()

# Set OpenAI API key in environment for MetaGPT
# os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")
# os.environ["OPENAI_API_MODEL"] = os.getenv("OPENAI_API_MODEL", "gpt-4-turbo")

logging.basicConfig(level=logging.DEBUG)
# logging.debug(f"OpenAI API Key set: {bool(os.getenv('OPENAI_API_KEY'))}")
# logging.debug(f"OpenAI Model: {os.getenv('OPENAI_API_MODEL')}")

# Import MetaGPT AFTER setting environment variables
# Some versions of MetaGPT call `Config.default()` at import time which
# validates required fields and can raise if env/yaml config isn't present.
# Insert a lightweight stub for `metagpt.config2` first to avoid that
# import-time validation; the stub provides minimal attributes the
# rest of the package expects so we can proceed safely.
import sys
import types

from metagpt.config2 import Config, LLMConfig, LLMType
from metagpt.const import CONFIG_ROOT
from metagpt.team import Team
from metagpt.roles import ProductManager, Architect, ProjectManager, Engineer
import pprint

print("--- MetaGPT Configuration ---")
print(f"Config Root Directory: {CONFIG_ROOT}")
print("Config Loaded:")
lconfig = Config.default()
pprint.pprint(vars(lconfig.llm))
print("-----------------------------")

rport = os.getenv('REDIS_PORT', 6379)
rhost = os.getenv('REDIS_HOST', 'redis')
logging.info(f"Connecting to Redis at {rhost}:{rport}")
r = redis.Redis(host=rhost, port=rport, decode_responses=True)

async def run_metagpt(idea: str, project_name: str):
    """Run MetaGPT with explicit configuration"""
  
    # Create team with explicit configuration
    company = Team()
    company.hire([
        ProductManager(),
        Architect(), 
        ProjectManager(),
        Engineer()
    ])
    company.invest(investment=3.0)
    company.run_project(idea=idea)
    await company.run(n_round=5)
    
    return os.path.abspath(f"workspace/{project_name}")

async def worker_loop():
    logging.info("MetaGPT Worker started. Listening for tasks...")
    while True:
        # Blocking pop from Redis queue
        task_data = r.blpop("dev_tasks", timeout=0)
        if task_data:
            _, message = task_data
            data = json.loads(message)
            task_id = data['task_id']
            requirement = data['requirement']
            project_name = f"project_{task_id}"

            logging.info(f"Processing task {task_id}: {requirement}")
            try:
                path = await run_metagpt(requirement, project_name)
                r.setex(f"result:{task_id}", 3600, path) # Store result for 1 hour
            except Exception as e:
                r.setex(f"result:{task_id}", 3600, f"Error: {str(e)}")

if __name__ == "__main__":
    asyncio.run(worker_loop())