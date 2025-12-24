"""
Tests for src.utils.secrets module.
"""

import json
from unittest.mock import MagicMock, patch

import pytest

from src.utils.secrets import get_secret


def test_get_secret_success(monkeypatch):
    """Test get_secret function with mocked boto3 client."""
    # Mock secret data
    mock_secret = {
        "database": "test_db",
        "username": "test_user",
        "password": "test_pass",
        "host": "localhost",
        "port": "5432",
    }
    
    # Create a mock boto3 client
    mock_client = MagicMock()
    mock_response = {
        "SecretString": json.dumps(mock_secret)
    }
    mock_client.get_secret_value.return_value = mock_response
    
    # Mock boto3.client to return our mock client
    def mock_boto3_client(service_name, region_name):
        assert service_name == "secretsmanager"
        assert region_name == "us-east-1"
        return mock_client
    
    monkeypatch.setattr("src.utils.secrets.boto3.client", mock_boto3_client)
    
    # Call the function
    result = get_secret("my-secret-name", "us-east-1")
    
    # Verify results
    assert result == mock_secret
    assert result["database"] == "test_db"
    assert result["username"] == "test_user"
    mock_client.get_secret_value.assert_called_once_with(SecretId="my-secret-name")


def test_get_secret_default_region(monkeypatch):
    """Test get_secret with default region (us-east-1)."""
    mock_secret = {"key": "value"}
    
    mock_client = MagicMock()
    mock_client.get_secret_value.return_value = {
        "SecretString": json.dumps(mock_secret)
    }
    
    def mock_boto3_client(service_name, region_name):
        assert region_name == "us-east-1"  # Default region
        return mock_client
    
    monkeypatch.setattr("src.utils.secrets.boto3.client", mock_boto3_client)
    
    result = get_secret("my-secret")
    assert result == mock_secret


def test_get_secret_custom_region(monkeypatch):
    """Test get_secret with custom region."""
    mock_secret = {"key": "value"}
    
    mock_client = MagicMock()
    mock_client.get_secret_value.return_value = {
        "SecretString": json.dumps(mock_secret)
    }
    
    def mock_boto3_client(service_name, region_name):
        assert region_name == "eu-west-1"  # Custom region
        return mock_client
    
    monkeypatch.setattr("src.utils.secrets.boto3.client", mock_boto3_client)
    
    result = get_secret("my-secret", "eu-west-1")
    assert result == mock_secret

