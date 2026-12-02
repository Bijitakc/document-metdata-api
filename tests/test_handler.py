import json
from unittest.mock import Mock

import boto3
import document_metadata.handler as handler_module


def test_create_document_stores_metadata(monkeypatch):
    # Mock AWS services so we don't need a real AWS account.
    s3 = Mock()
    ssm = Mock()

    ssm.get_parameter.return_value = {
        "Parameter": {
            "Value": json.dumps(["report", "invoice", "contract"])
        }
    }

    clients = {
        "s3": s3,
        "ssm": ssm,
    }

    monkeypatch.setattr(
        boto3,
        "client",
        lambda service_name, **kwargs: clients[service_name]
    )

    monkeypatch.setenv("DOCUMENTS_BUCKET", "test-documents")
    monkeypatch.setenv(
        "DOCUMENT_TYPES_PARAMETER",
        "/document-metadata/allowed-types"
    )

    event = {
        "version": "2.0",
        "rawPath": "/documents",
        "requestContext": {
            "http": {
                "method": "POST",
                "path": "/documents"
            }
        },
        "body": json.dumps({
            "name": "report.pdf",
            "document_type": "report"
        }),
        "isBase64Encoded": False
    }

    response = handler_module.handler(event, None)

    assert response["statusCode"] == 201

    response_body = json.loads(response["body"])

    assert response_body["name"] == "report.pdf"
    assert response_body["document_type"] == "report"
    assert "document_id" in response_body
    assert "created_at" in response_body

    # Verify that the record was actually sent to S3.
    s3.put_object.assert_called_once()

    stored_record = s3.put_object.call_args.kwargs

    assert stored_record["Bucket"] == "test-documents"
    assert stored_record["Key"].startswith("documents/")

    assert json.loads(stored_record["Body"]) == response_body