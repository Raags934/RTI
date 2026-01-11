"""
Pytest configuration and shared fixtures.
This file is automatically loaded by pytest.
"""

import importlib


def patch_both_execute_functions(monkeypatch, module_path, fake_function):
    """
    Patch execute_query in the specified module AND all helper modules.
    This ensures that both direct database calls and helper function calls use the mock.
    
    Args:
        monkeypatch: pytest's monkeypatch fixture
        module_path: Path to the lambda module (e.g., "src.lambdas.add_idea.main")
        fake_function: The mock function to use for execute_query
    """
    # List of all helper modules that use execute_query
    helper_modules_with_db = [
        "src.helpers.audit_helper",
        "src.helpers.comment_helper",
        "src.helpers.workflow_activity_helper",
        "src.helpers.notification_helper",
    ]
    
    # Patch execute_query in the main module if it exists
    try:
        module = importlib.import_module(module_path)
        if hasattr(module, "execute_query"):
            monkeypatch.setattr(f"{module_path}.execute_query", fake_function)
    except ImportError:
        pass
    
    # Patch execute_query in all helper modules
    for helper_module_path in helper_modules_with_db:
        try:
            helper_module = importlib.import_module(helper_module_path)
            if hasattr(helper_module, "execute_query"):
                monkeypatch.setattr(f"{helper_module_path}.execute_query", fake_function)
        except ImportError:
            # If helper module doesn't exist or can't be imported, skip it
            pass