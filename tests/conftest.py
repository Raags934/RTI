"""
Pytest configuration and shared fixtures.
This file is automatically loaded by pytest.
"""

import importlib


def patch_both_execute_functions(monkeypatch, module_path, fake_function):
    """
    Helper function to patch BOTH execute_query and execute_query_env.
    This makes tests work regardless of which function is currently imported in the lambda.

    Args:
        monkeypatch: pytest's monkeypatch fixture
        module_path: String path to the module (e.g., "src.lambdas.add_idea.main")
        fake_function: The fake function to use for both patches
    """
    # Import the module to check what attributes exist
    module = importlib.import_module(module_path)

    # Patch execute_query if it exists in the module
    if hasattr(module, "execute_query"):
        monkeypatch.setattr(f"{module_path}.execute_query", fake_function)

    # Patch execute_query_env if it exists in the module
    if hasattr(module, "execute_query_env"):
        monkeypatch.setattr(f"{module_path}.execute_query_env", fake_function)
