import asyncio 
from llama_runtime import LlamaRuntime 
from nats_client import NatsClient 
from datetime import datetime
from worker import Worker
from store import AgentStore
from activator import AgentActivator
from gui import ActivationWindow
from metadata import AgentMetadataBuilder
from model_selector import ModelSelector
from check_if_agent_exists import CheckIfAgentExists

async def main():

    store = AgentStore()
    activator = AgentActivator()
    window = ActivationWindow()
    metadata_builder = AgentMetadataBuilder()
    model_selector = ModelSelector()
    agent_check = CheckIfAgentExists()


    agent_check.check()

    if not store.exists():
        key = window.show()
        if not key:
            raise RuntimeError("Registration key is required")

        result = activator.activate(key)
        store.save_credentials(
            result["agentId"],
            result["secretKey"],
        )

    model_name = model_selector.show()

    runtime = LlamaRuntime(model_name) 
    await runtime.start() 
    print( "Python agent boot complete" )

    await store.save_model_config()    
    credentials = store.load_credentials()
    config = store.load_config()
    agent_metadata = metadata_builder.build(credentials, config)

    print(agent_metadata)
     

    nats_client = NatsClient(credentials["agent_id"]) 
    await nats_client.connect() 
    await nats_client.publish( "agent.registered", {
        "agentId": credentials["agent_id"],
        "secretKey": credentials["secret_key"],
        "eventType": "agent.registered",
        "timestamp": datetime.utcnow().isoformat(), 
        "data": agent_metadata, 
        }, 
    ) 
    
    print( f"Agent registered: {credentials["agent_id"]}" ) 
    
    worker = Worker( nats_client, credentials, ) 
    await worker.start() 

    while True: 
        await asyncio.sleep(60) 
    

if __name__ == "__main__": asyncio.run(main()) 