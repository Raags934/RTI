"""API authorizer lambda for REST APIs"""
import json
import logging
import os
import boto3

log = logging.getLogger()
log.setLevel(logging.INFO)


def lambda_handler(event, context):
    log.info("Lambda Request ID: %s", context.aws_request_id)
    log.info("Event: %s", event)

    secret_name = os.environ["SECRET_NAME"]
    secret_param = os.environ["SECRET_PARAM"]
    region = os.environ["REGION"]

    session = boto3.session.Session()
    client = session.client(
        service_name="secretsmanager",
        region_name=region,
    )

    get_secret_value_response = client.get_secret_value(
        SecretId=secret_name
    )
    secret_string = json.loads(
        get_secret_value_response.get("SecretString", "{}")
    )

    expected_api_key = secret_string.get(secret_param)
    received_api_key = event["headers"].get("x-api-key")

    if expected_api_key != received_api_key:
        response = generate_deny(received_api_key, event["methodArn"])
        return json.loads(response)

    response = generate_allow(received_api_key, event["methodArn"])
    return json.loads(response)


def generate_policy(principal_id, effect, resource):
    auth_response = {
        "principalId": principal_id,
    }

    if effect and resource:
        auth_response["policyDocument"] = {
            "Version": "2012-10-17",
            "Statement": [
                {
                    "Action": "execute-api:Invoke",
                    "Effect": effect,
                    "Resource": resource,
                }
            ],
        }

    auth_response["context"] = {}
    return json.dumps(auth_response)


def generate_allow(principal_id, resource):
    return generate_policy(principal_id, "Allow", resource)


def generate_deny(principal_id, resource):
    return generate_policy(principal_id, "Deny", resource)
