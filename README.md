# Document Metadata API

A Python serverless API for managing document metadata, built using AWS Lambda, API Gateway, Amazon S3, Terraform, and GitHub Actions.

## Project Goals

- Build a Python serverless API.
- Provision AWS infrastructure using Terraform.
- Implement least-privilege IAM permissions.
- Automate testing and infrastructure security scanning.
- Deploy through GitHub Actions using AWS OIDC.
- Implement monitoring and operational safeguards.

## Architecture

API Gateway HTTP API → AWS Lambda → Amazon S3

Lambda also retrieves configuration from AWS Systems Manager Parameter Store.

## Development

Local development uses Docker and LocalStack for supported AWS service emulation.

## Status

Under development.
