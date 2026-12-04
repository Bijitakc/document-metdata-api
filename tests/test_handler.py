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


def test_get_document_returns_metadata(monkeypatch):
    s3 = Mock()

    document = {
        "document_id": "test-123",
        "name": "report.pdf",
        "document_type": "report",
        "created_at": "2026-12-04T10:00:00+00:00",
    }

    s3.get_object.return_value = {
        "Body": Mock(read=Mock(return_value=json.dumps(document).encode()))
    }

    monkeypatch.setattr(
        boto3,
        "client",
        lambda service_name, **kwargs: s3,
    )

    monkeypatch.setenv("DOCUMENTS_BUCKET", "test-documents")

    event = {
        "version": "2.0",
        "rawPath": "/documents/test-123",
        "requestContext": {
            "http": {
                "method": "GET",
                "path": "/documents/test-123",
            }
        },
        "body": None,
        "isBase64Encoded": False,
    }

    response = handler_module.handler(event, None)

    assert response["statusCode"] == 200
    assert json.loads(response["body"]) == document

    s3.get_object.assert_called_once_with(
        Bucket="test-documents",
        Key="documents/test-123.json",
    )
