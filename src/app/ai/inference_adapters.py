from typing import Optional
try:
    from llama_cpp import Llama
except Exception:  # noqa: BLE001
    Llama = None


class LlamaCppGenerator:
    def __init__(self, model_path: str):
        if Llama is None:
            raise RuntimeError("llama_cpp not installed; install to use gguf backend")
        self.client = Llama(model_path=model_path, n_ctx=2048, verbose=False)

    def generate(self, prompt: str) -> str:
        output = self.client(prompt, max_tokens=256, stop=["</s>"])
        return output["choices"][0]["text"]




