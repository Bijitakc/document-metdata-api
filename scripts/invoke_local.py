import json

from pathlib import Path
from document_metadata.handler import handler
from dotenv import load_dotenv


# Project root is the parent of the scripts directory.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
ENV_FILE = PROJECT_ROOT / ".env.local"

loaded = load_dotenv(ENV_FILE)


event_post = {
    "version": "2.0",
    "rawPath": "/documents",
    "requestContext": {
        "http": {
            "method": "POST",
            "path": "/documents",
        }
    },
    "body": json.dumps({
        "name": "report.pdf",
        "document_type": "report",
    }),
    "isBase64Encoded": False,
}

event_get = {
    "version": "2.0",
    "rawPath": "/documents/026169f2-dd05-49e0-be7d-3b394a9054b1",
    "requestContext": {
        "http": {
            "method": "GET",
            "path": "/documents/026169f2-dd05-49e0-be7d-3b394a9054b1",
        }
    },
    "body": None,
    "isBase64Encoded": False,
}

response = handler(event_get, None)

print(f"Status: {response['statusCode']}")
print(
    "Response:",
    json.dumps(json.loads(response["body"]), indent=2),
)
