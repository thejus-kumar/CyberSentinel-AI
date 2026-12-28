

import json
import requests


OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:1.5b"


class LLMClient:

    def __init__(self, model=MODEL_NAME):
        self.model = model
        self.url = OLLAMA_URL

    def generate(self, prompt, system_prompt=None, json_mode=False):

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_ctx": 4096,
                "num_predict": 512
            }
        }

        if system_prompt:
            payload["system"] = system_prompt

        if json_mode:
            payload["format"] = "json"

        try:
            response = requests.post(
                self.url,
                json=payload,
                timeout=120
            )

            response.raise_for_status()

            result = response.json()
            output = result["response"].strip()

            if json_mode:
                return json.loads(output)

            return output

        except requests.exceptions.ConnectionError:
            raise RuntimeError(
                "Cannot connect to Ollama. Ensure Ollama is running."
            )

        except requests.exceptions.Timeout:
            raise RuntimeError(
                "LLM response timed out."
            )

        except requests.exceptions.RequestException as error:
            raise RuntimeError(
                f"Ollama API error: {error}"
            )

        except json.JSONDecodeError:
            raise RuntimeError(
                "LLM returned invalid JSON."
            )
