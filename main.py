import asyncio 
from llama_runtime import LlamaRuntime 
from nats_client import NatsClient 
from datetime import datetime
from worker import Worker
from store import AgentStore
from activator import AgentActivator
from gui import ActivationWindow
from metadata import AgentMetadataBuilder

async def main():

    store = AgentStore()
    activator = AgentActivator()
    window = ActivationWindow()
    metadata_builder = AgentMetadataBuilder()

    if store.exists():
        credentials = store.load_credentials()
        config = store.load_config()
    else:
        key = window.show()
        if not key:
            raise RuntimeError("Registration key is required")

        result = activator.activate(key)
        store.save_credentials(
            result["agentId"],
            result["secretKey"],
        )

        credentials = store.load_credentials()
        config = store.load_config()
        
    agent_metadata = metadata_builder.build(credentials, config)


    runtime = LlamaRuntime() 
    await runtime.start() 
    print( "Python agent boot complete" ) 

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