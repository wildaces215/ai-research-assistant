"""
Ollama Configuration and Management
Supports both local Ollama and Ollama Cloud
"""

import os
import requests
from typing import Optional, List
from dotenv import load_dotenv
import sys

load_dotenv()


class OllamaConfig:
    DEFAULT_MODEL = "glm-5:cloud"
    DEFAULT_HOST = "http://localhost:11434"
    DEFAULT_CLOUD_HOST = "https://api.ollama.cloud"

    DEFAULT_PARAMS = {
        "num_ctx": 8192,
        "num_predict": 4096,
        "temperature": 0.1,
    }

    def __init__(
        self,
        model: Optional[str] = None,
        host: Optional[str] = None,
        api_key: Optional[str] = None,
        temperature: Optional[float] = None,
        use_cloud: bool = False,
    ):
        self.api_key = api_key or os.getenv("OLLAMA_API_KEY", "")
        self.use_cloud = use_cloud or bool(self.api_key)

        if self.use_cloud:
            self.model = model or os.getenv("OLLAMA_MODEL", self.DEFAULT_MODEL)
            self.host = host or os.getenv("OLLAMA_CLOUD_HOST", self.DEFAULT_CLOUD_HOST)
        else:
            self.model = model or os.getenv("OLLAMA_MODEL", self.DEFAULT_MODEL)
            self.host = host or os.getenv("OLLAMA_HOST", self.DEFAULT_HOST)

        self.temperature = temperature or float(os.getenv("OLLAMA_TEMPERATURE", "0.1"))
        self.base_url = f"{self.host}/api"
        self.params = {
            "num_ctx": int(os.getenv("OLLAMA_NUM_CTX", "8192")),
            "num_predict": int(os.getenv("OLLAMA_NUM_PREDICT", "4096")),
            "temperature": self.temperature,
        }

    def get_headers(self) -> dict:
        """Get headers for API requests"""
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    def is_ollama_running(self) -> bool:
        try:
            response = requests.get(
                f"{self.host}", headers=self.get_headers(), timeout=10
            )
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False

    def get_available_models(self) -> List[str]:
        if not self.is_ollama_running():
            return []

        try:
            response = requests.get(
                f"{self.base_url}/tags", headers=self.get_headers(), timeout=10
            )
            if response.status_code == 200:
                data = response.json()
                return [model["name"] for model in data.get("models", [])]
            return []
        except requests.exceptions.RequestException:
            return []

    def is_model_available(self, model_name: Optional[str] = None) -> bool:
        model = model_name or self.model

        if self.use_cloud:
            return True

        available_models = self.get_available_models()
        return any(model in m for m in available_models)

    def pull_model(self, model_name: Optional[str] = None) -> bool:
        if self.use_cloud:
            print(f"Using Ollama Cloud - model '{self.model}' should be available")
            return True

        model = model_name or self.model

        if not self.is_ollama_running():
            print(f"Error: Ollama is not running at {self.host}")
            print("Please start Ollama first: ollama serve")
            return False

        print(f"Pulling model: {model}...")
        try:
            response = requests.post(
                f"{self.base_url}/pull",
                json={"name": model},
                headers=self.get_headers(),
                stream=True,
                timeout=300,
            )

            for line in response.iter_lines():
                if line:
                    print(f"  {line.decode('utf-8')}")

            return response.status_code == 200
        except requests.exceptions.RequestException as e:
            print(f"Error pulling model: {e}")
            return False

    def ensure_model_available(self, auto_pull: bool = True) -> bool:
        if self.use_cloud:
            return True

        if self.is_model_available():
            return True

        print(f"Model '{self.model}' not found locally.")

        if auto_pull:
            print(f"Attempting to pull '{self.model}'...")
            return self.pull_model()
        else:
            print(f"Please pull the model manually: ollama pull {self.model}")
            return False

    def get_model_info(self, model_name: Optional[str] = None) -> dict:
        model = model_name or self.model

        if not self.is_ollama_running():
            return {"error": "Ollama not running"}

        try:
            response = requests.post(
                f"{self.base_url}/show",
                json={"name": model},
                headers=self.get_headers(),
                timeout=10,
            )
            if response.status_code == 200:
                return response.json()
            return {"error": f"Model {model} not found"}
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}

    def print_status(self):
        print("\n" + "=" * 50)
        print("Ollama Configuration Status")
        print("=" * 50)
        print(f"Mode: {'Ollama Cloud' if self.use_cloud else 'Local Ollama'}")
        print(f"Host: {self.host}")
        print(f"Model: {self.model}")
        print(f"Temperature: {self.temperature}")
        print(f"Context Window: {self.params['num_ctx']}")
        print(f"Max Output Tokens: {self.params['num_predict']}")

        if self.api_key:
            print(f"API Key: {'*' * 8}{self.api_key[-4:]}")

        print(f"Ollama Running: {self.is_ollama_running()}")

        if self.is_ollama_running() and not self.use_cloud:
            available = self.get_available_models()
            print(f"Available Models: {len(available)}")
            if available:
                for m in available[:5]:
                    print(f"  - {m}")
                if len(available) > 5:
                    print(f"  ... and {len(available) - 5} more")

            model_available = self.is_model_available()
            print(f"Model '{self.model}' Available: {model_available}")

            if not model_available:
                print(f"\nTo pull the model, run: ollama pull {self.model}")

        print("=" * 50 + "\n")

    def get_llm_config(self) -> dict:
        """Get configuration for ChatOllama"""
        config = {
            "model": self.model,
            "temperature": self.temperature,
            "num_ctx": self.params["num_ctx"],
            "num_predict": self.params["num_predict"],
        }

        if self.use_cloud or self.api_key:
            config["base_url"] = self.host

        return config


def check_and_setup_ollama(
    model: str = None, auto_pull: bool = True, api_key: str = None
) -> OllamaConfig:
    config = OllamaConfig(model=model, api_key=api_key)

    if config.use_cloud:
        print(f"\nUsing Ollama Cloud with model: {config.model}")
        if not config.api_key:
            print("Warning: OLLAMA_API_KEY not set. Set it in .env or via --api-key")
            sys.exit(1)
        return config

    if not config.is_ollama_running():
        print("\nError: Ollama is not running!")
        print("\nTo start Ollama:")
        print("  1. Install Ollama from: https://ollama.ai")
        print("  2. Run: ollama serve")
        print(f"  3. Pull the model: ollama pull {config.model}")
        sys.exit(1)

    if not config.is_model_available():
        if auto_pull:
            print(f"\nModel '{config.model}' not found. Pulling...")
            success = config.pull_model()
            if not success:
                print(f"\nFailed to pull model. Please run manually:")
                print(f"  ollama pull {config.model}")
                sys.exit(1)
        else:
            print(f"\nModel '{config.model}' not found locally.")
            print(f"Please pull it first: ollama pull {config.model}")
            sys.exit(1)

    return config


if __name__ == "__main__":
    config = OllamaConfig()
    config.print_status()
