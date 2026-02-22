import pytest
import os
from playwright.sync_api import sync_playwright


@pytest.fixture(scope="session")
def browser_context_args():
    """Configurações do contexto do browser para simular um usuário real"""
    return {
        "viewport": {"width": 1366, "height": 768},
        "ignore_https_errors": True,
        "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "extra_http_headers": {
            "Accept-Language": "pt-BR,pt;q=0.9,en;q=0.8"
        }
    }


@pytest.fixture(scope="session") 
def browser_type_launch_args():
    """Argumentos para inicializar o browser"""
    is_github_actions = os.getenv("GITHUB_ACTIONS") == "true"
    
    if is_github_actions:
        return {
            "headless": True,
            "args": [
                "--no-sandbox",
                "--disable-dev-shm-usage",
                "--disable-gpu",
                "--disable-features=VizDisplayCompositor",
                "--disable-blink-features=AutomationControlled"
            ]
        }
    else:
        return {
            "headless": False,
            "slow_mo": 2000,
            "args": [
                "--disable-blink-features=AutomationControlled",
                "--disable-features=VizDisplayCompositor",
                "--no-sandbox",
                "--disable-dev-shm-usage"
            ]
        }