# FinSystem-Agents: Distributed Edition

An autonomous multi-agent system for end-to-end technical delivery, now decoupled into distributed microservices.

## 🛠 Framework Roles
- **CrewAI (Orchestrator)**: The "Brain" that manages high-level logic and delegates tasks via Redis.
- **MetaGPT (Dev Worker)**: The "Factory" that handles the internal SDLC (Design -> Code -> Test -> Debug).
- **OpenHands (Ops Worker)**: The "Hands" that execute terminal commands and interact with AWS.
- **Redis (Message Broker)**: The communication layer that enables asynchronous task distribution between services.

## 🏗 Distributed Architecture
The system is split into four specialized Docker containers to ensure environment isolation and scalability:
1. **crewai-service**: Orchestrates the workflow.
2. **metagpt-service**: Isolated environment for MetaGPT (requires Node.js/Mermaid).
3. **openhands-service**: Isolated environment for deployment (requires AWS CLI/Playwright).
4. **redis**: Standard Redis image for message queuing.

# FinSystem-Agents: Distributed Edition

An autonomous multi-agent system for end-to-end technical delivery, now decoupled into distributed microservices.

## 🏗 System Architecture
The following diagram illustrates the containerized microservices and their shared resources.

```mermaid
graph TD
    User((User)) --> CrewAI[crewai-service<br/>Orchestrator]
    
    subgraph "Messaging Layer"
        Redis[(Redis<br/>Message Broker)]
    end
    
    subgraph "Workers"
        MetaGPT[metagpt-service<br/>Dev Worker]
        OpenHands[openhands-service<br/>Ops Worker]
    end
    
    subgraph "Storage"
        Workspace[(Shared Workspace<br/>Docker Volume)]
    end
    
    CrewAI <--> Redis
    Redis <--> MetaGPT
    Redis <--> OpenHands
    
    MetaGPT --> Workspace
    OpenHands --> Workspace
    OpenHands --> AWS((AWS Cloud))
```


## 📁 Folder Structure
```text
finSystem-Distributed/
├── crewai-service/
│   ├── Dockerfile           # Minimal Python image for orchestration
│   ├── main.py              # CrewAI Manager logic
│   └── requirements.txt     # crewai, redis, python-dotenv
├── metagpt-service/
│   ├── Dockerfile           # MetaGPT + Mermaid CLI environment
│   ├── metagpt_engine.py    # Dev Worker loop
│   └── requirements.txt     # metagpt, faiss-cpu, redis
├── openhands-service/
│   ├── Dockerfile           # OpenHands + AWS CLI + Playwright environment
│   ├── openhands_ops.py     # Ops Worker loop
│   └── requirements.txt     # openhands-sdk, playwright, redis
├── workspace/               # Shared volume for generated code
├── .env                     # Global API and AWS keys
└── compose.yml              # Multi-container orchestration├── shared/
│   └── redis_client.py      # Shared Redis communication logic
├── .env                     # Global configuration
├── compose.yml              # Orchestration for all containers
├── READ.md              
└── requirements.txt
```

## ⚙️ Prerequisites
1. Docker & Docker Compose: Installed on your host machine.

2. API Keys: Required in your .env file:
    - OPENAI_API_KEY: For CrewAI and MetaGPT logic.
    - ANTHROPIC_API_KEY: For OpenHands (Claude 3.5 Sonnet).
    - AWS Credentials: AWS_ACCESS_KEY_ID, AWS_SECRET_ACCESS_KEY, and AWS_REGION.

## 🚀 Getting Started

##### 1. Configuration
Copy the .env.example to .env and fill in your credentials. Ensure REDIS_HOST is set to redis for internal container communication.

##### 2. Deployment
Build and start all services using Docker Compose:
```
docker-compose up --build
```
##### 3. Monitoring
    - Logs: View the orchestration progress by checking the crewai container logs.
    - Artifacts: Generated code and deployment packages will appear in the local ./workspace directory, which is shared across all service containers.

## 🔄 Workflow logic
1. CrewAI publishes a development requirement to the dev_tasks queue in Redis.

2. MetaGPT Worker pulls the task, generates/tests the code in the shared workspace, and publishes a completion message.

3. OpenHands Worker receives the completion signal, packages the code, and uses the AWS CLI to deploy it to Lambda.