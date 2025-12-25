"""
Pytest configuration and shared fixtures.
This file is automatically loaded by pytest.
"""

import importlib


def patch_both_execute_functions(monkeypatch, module_path, fake_function):
    module = importlib.import_module(module_path)
    # Patch execute_query if it exists in the module
    if hasattr(module, "execute_query"):
        monkeypatch.setattr(f"{module_path}.execute_query", fake_function)