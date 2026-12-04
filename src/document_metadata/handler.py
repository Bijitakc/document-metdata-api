import json
import os
from datetime import datetime, timezone
from uuid import uuid4

import boto3


def handler(event: dict, context: object) -> dict:
    """Process an API Gateway HTTP API v2 event."""

    # Extract the HTTP request information.
    http = event.get("requestContext", {}).get("http", {})
    method = http.get("method")
    path = event.get("rawPath", "")

    # Handle POST /documents.
    if method == "POST" and path == "/documents":
        return create_document(event)

    # Handle GET /documents/{document_id}.
    if method == "GET" and path.startswith("/documents/"):
        document_id = path.removeprefix("/documents/")

        return get_document(document_id)

    return {
        "statusCode": 404,
        "body": json.dumps({"error": "Not found"}),
    }


def create_document(event):
    """POST document's metadata to S3."""
    # Parse the incoming JSON request body.
    try:
        body = event.get("body") or ""
        payload = json.loads(body)
    except json.JSONDecodeError:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Invalid JSON"}),
        }

    # Validate the incoming data.
    if not isinstance(payload, dict):
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Request body must be a JSON object"}),
        }

    name = payload.get("name")
    document_type = payload.get("document_type")

    if not isinstance(name, str) or not name.strip():
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "A valid document name is required"}),
        }

    if not isinstance(document_type, str) or not document_type.strip():
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "A valid document type is required"}),
        }

    # Read the allowed document types from SSM.
    endpoint_url = os.getenv("AWS_ENDPOINT_URL")
    ssm = boto3.client(
        "ssm", endpoint_url=endpoint_url
    )
    parameter_name = os.environ["DOCUMENT_TYPES_PARAMETER"]
    parameter = ssm.get_parameter(Name=parameter_name)
    allowed_types = json.loads(parameter["Parameter"]["Value"])

    if document_type not in allowed_types:
        return {
            "statusCode": 400,
            "body": json.dumps({"error": "Unsupported document type"}),
        }

    # Generate the document metadata.
    document = {
        "document_id": str(uuid4()),
        "name": name.strip(),
        "document_type": document_type,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    # Store the metadata in S3.
    s3 = boto3.client(
        "s3", endpoint_url=endpoint_url
    )

    s3.put_object(
        Bucket=os.environ["DOCUMENTS_BUCKET"],
        Key=f"documents/{document['document_id']}.json",
        Body=json.dumps(document),
        ContentType="application/json",
    )

    # Return the created document.
    return {
        "statusCode": 201,
        "headers": {
            "Content-Type": "application/json",
        },
        "body": json.dumps(document),
    }


def get_document(document_id: str) -> dict:
    """Retrieve a document's metadata from S3."""

    s3 = boto3.client(
        "s3",
        endpoint_url=os.getenv("AWS_ENDPOINT_URL"),
    )

    try:
        response = s3.get_object(
            Bucket=os.environ["DOCUMENTS_BUCKET"],
            Key=f"documents/{document_id}.json",
        )
    except s3.exceptions.NoSuchKey:
        return {
            "statusCode": 404,
            "body": json.dumps({"error": "Document not found"}),
        }

    document = json.loads(response["Body"].read())

    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(document),
    }
