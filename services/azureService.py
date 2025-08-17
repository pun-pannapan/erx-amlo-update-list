from azure.cosmos.aio import CosmosClient
from config import (
    AZURE_COSMOS_CONNECTION_STRING,
    AZURE_COSMOS_DB,
    AZURE_COSMOS_CONTAINER
)
from json import loads


async def upsert_amlo_list(df):
    async with CosmosClient.from_connection_string(AZURE_COSMOS_CONNECTION_STRING) as client:
        database = client.get_database_client(AZURE_COSMOS_DB)
        container = database.get_container_client(AZURE_COSMOS_CONTAINER)
        list_of_jsons = df.to_json(orient='records', lines=True).splitlines()
        for row in list_of_jsons:
            await container.upsert_item(loads(row))

        print("update list complete")