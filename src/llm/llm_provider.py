
import requests
from typing import Optional


class OllamaLLM:

    def __init__(
        self,
        model_name: str = "qwen3:1.7b",
        base_url: str = "http://localhost:11434"
    ):
        self.model_name = model_name
        self.api_url = f"{base_url}/api/generate"

    def generate_response(
        self,
        prompt: str,
        temperature: float = 0.2
    ) -> str:

        if not prompt or not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        payload = {
            "model": self.model_name,
            "prompt": prompt,
            "stream": False,
            "think": False,
            "options": {
                "temperature": temperature,
                "num_predict": 200,
                "num_ctx": 2048
            }
        }

        try:
            response = requests.post(
                self.api_url,
                json=payload,
                timeout=180
            )

            response.raise_for_status()

            result = response.json()

            return result.get("response", "").strip()

        except requests.exceptions.ConnectionError as error:
            raise RuntimeError(
                "Cannot connect to Ollama. "
                "Make sure Ollama is running."
            ) from error

        except requests.exceptions.Timeout as error:
            raise RuntimeError(
                "Ollama request timed out."
            ) from error

        except requests.exceptions.RequestException as error:
            raise RuntimeError(
                f"Ollama API request failed: {error}"
            ) from error
