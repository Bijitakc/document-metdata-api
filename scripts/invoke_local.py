import json

from document_metadata.handler import handler


event = {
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

response = handler(event, None)

print(f"Status: {response['statusCode']}")
print(
    "Response:",
    json.dumps(json.loads(response["body"]), indent=2),
)
