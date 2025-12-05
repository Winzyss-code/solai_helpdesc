import os
from typing import List, Optional, Tuple

try:
    import torch
    TORCH_AVAILABLE = True
except ImportError:
    TORCH_AVAILABLE = False
    torch = None

try:
    from transformers import AutoModelForCausalLM, AutoTokenizer, AutoModel
    from sentence_transformers import SentenceTransformer
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    AutoModelForCausalLM = None
    AutoTokenizer = None
    AutoModel = None
    SentenceTransformer = None

from .inference_adapters import LlamaCppGenerator
from ..config import get_settings
from ..utils.logger import get_logger

logger = get_logger(__name__)
settings = get_settings()


class ModelLoader:
    def __init__(self):
        self.device = "cuda" if (TORCH_AVAILABLE and torch and torch.cuda.is_available()) else "cpu"
        self.generator = None
        self.classifier = None
        self.embedding_model = None
        self.generator_tokenizer = None
        self.classifier_tokenizer = None
        self._load_models()

    def _load_models(self):
        # Check if models are GGUF files (use llama.cpp) or transformers models
        generator_is_gguf = settings.model_generator_path.endswith('.gguf')
        classifier_is_gguf = settings.model_classifier_path.endswith('.gguf')
        
        # Load generator model
        if generator_is_gguf:
            try:
                logger.info("Loading generator model via llama.cpp: %s", settings.model_generator_path)
                self.generator = LlamaCppGenerator(model_path=settings.model_generator_path)
                logger.info("Generator model loaded successfully")
            except Exception as exc:  # noqa: BLE001
                logger.error("Failed to load generator model: %s", exc)
                self.generator = None
        elif TRANSFORMERS_AVAILABLE:
            try:
                logger.info("Loading generator model via transformers: %s", settings.model_generator_path)
                self.generator = AutoModelForCausalLM.from_pretrained(
                    settings.model_generator_path,
                    device_map="auto" if self.device == "cuda" else None,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                    low_cpu_mem_usage=True,
                    trust_remote_code=True,
                )
                self.generator_tokenizer = AutoTokenizer.from_pretrained(settings.model_generator_path)
                logger.info("Generator model loaded successfully")
            except Exception as exc:  # noqa: BLE001
                logger.warning("Failed to load generator via transformers, trying llama.cpp: %s", exc)
                try:
                    self.generator = LlamaCppGenerator(model_path=settings.model_generator_path)
                except Exception:  # noqa: BLE001
                    logger.error("Failed to load generator model")
                    self.generator = None
        else:
            logger.warning("Transformers not available and model is not GGUF format")
            self.generator = None

        # Load classifier model
        if classifier_is_gguf:
            try:
                logger.info("Loading classifier model via llama.cpp: %s", settings.model_classifier_path)
                self.classifier = LlamaCppGenerator(model_path=settings.model_classifier_path)
                logger.info("Classifier model loaded successfully")
            except Exception as exc:  # noqa: BLE001
                logger.error("Failed to load classifier model: %s", exc)
                self.classifier = None
        elif TRANSFORMERS_AVAILABLE:
            try:
                logger.info("Loading classifier model via transformers: %s", settings.model_classifier_path)
                self.classifier = AutoModelForCausalLM.from_pretrained(
                    settings.model_classifier_path,
                    device_map="auto" if self.device == "cuda" else None,
                    torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
                    low_cpu_mem_usage=True,
                    trust_remote_code=True,
                )
                self.classifier_tokenizer = AutoTokenizer.from_pretrained(settings.model_classifier_path)
                logger.info("Classifier model loaded successfully")
            except Exception as exc:  # noqa: BLE001
                logger.warning("Failed to load classifier via transformers: %s", exc)
                self.classifier = None
        else:
            logger.warning("Transformers not available and classifier is not GGUF format")
            self.classifier = None

        # Load embeddings (optional, requires sentence-transformers)
        if TRANSFORMERS_AVAILABLE:
            try:
                logger.info("Loading embedding model: %s", settings.embedding_model_name)
                self.embedding_model = SentenceTransformer(settings.embedding_model_name, device=self.device)
                logger.info("Embedding model loaded successfully")
            except Exception as exc:  # noqa: BLE001
                logger.warning("Embedding model failed to load (optional): %s", exc)
                self.embedding_model = None
        else:
            logger.info("Embeddings not available (sentence-transformers not installed)")
            self.embedding_model = None

    def classify(self, text: str):
        if not self.classifier:
            # Fallback to heuristic
            category = "general"
            priority = "medium"
            department = "service-desk"
            if "vpn" in text.lower():
                category = "vpn"
                department = "network"
            return {"category": category, "priority": priority, "department": department, "confidence": 0.5}
        
        prompt = f"Classify the IT helpdesk ticket into category, priority, department.\nText: {text}\nReturn JSON."
        
        # Use llama.cpp if classifier is LlamaCppGenerator
        if isinstance(self.classifier, LlamaCppGenerator):
            decoded = self.classifier.generate(prompt)
        elif self.classifier_tokenizer:
            # Use transformers
            inputs = self.classifier_tokenizer(prompt, return_tensors="pt").to(self.device)
            outputs = self.classifier.generate(**inputs, max_new_tokens=64)
            decoded = self.classifier_tokenizer.decode(outputs[0], skip_special_tokens=True)
        else:
            # Fallback
            decoded = text
        
        # Parse result
        category = "general"
        priority = "medium"
        department = "service-desk"
        confidence = 0.6
        decoded_lower = decoded.lower()
        if "vpn" in decoded_lower or "vpn" in text.lower():
            category = "vpn"
            department = "network"
        elif "password" in decoded_lower or "password" in text.lower():
            category = "password_reset"
            department = "it-support"
            priority = "high"
        elif "printer" in decoded_lower or "printer" in text.lower():
            category = "printer"
            department = "facilities"
            priority = "low"
        return {"category": category, "priority": priority, "department": department, "confidence": confidence}

    def summarize(self, text: str) -> str:
        if not self.generator:
            return text[:200] + "..." if len(text) > 200 else text
        
        prompt = f"Summarize the following ticket in 3 sentences:\n{text}"
        
        # Use llama.cpp if generator is LlamaCppGenerator
        if isinstance(self.generator, LlamaCppGenerator):
            return self.generator.generate(prompt)
        elif self.generator_tokenizer:
            # Use transformers
            inputs = self.generator_tokenizer(prompt, return_tensors="pt").to(self.device)
            outputs = self.generator.generate(**inputs, max_new_tokens=120)
            return self.generator_tokenizer.decode(outputs[0], skip_special_tokens=True)
        else:
            return text[:200] + "..." if len(text) > 200 else text

    def embed(self, text: str) -> List[float]:
        if not self.embedding_model:
            return [0.0] * 384
        vec = self.embedding_model.encode(text, normalize_embeddings=True)
        return vec.tolist()

    def generate(self, query: str, context_docs: List[str]) -> Tuple[str, float]:
        if not self.generator:
            return "AI models not available. Please install models or llama-cpp-python.", 0.0
        context = "\n".join(context_docs)
        prompt = f"Using the context, answer the user query. Context:\n{context}\n\nQuestion: {query}\nAnswer:"
        
        # Use llama.cpp if generator is LlamaCppGenerator
        if isinstance(self.generator, LlamaCppGenerator):
            return self.generator.generate(prompt), 0.65
        elif hasattr(self.generator, "generate") and self.generator_tokenizer:
            # Use transformers
            inputs = self.generator_tokenizer(prompt, return_tensors="pt").to(self.device)
            outputs = self.generator.generate(**inputs, max_new_tokens=256)
            text = self.generator_tokenizer.decode(outputs[0], skip_special_tokens=True)
            return text, 0.7
        return "", 0.0


_model_loader: Optional[ModelLoader] = None


def get_model_loader() -> Optional[ModelLoader]:
    global _model_loader
    if _model_loader is None:
        try:
            _model_loader = ModelLoader()
        except Exception as exc:  # noqa: BLE001
            logger.error("Model loader init failed: %s", exc)
            _model_loader = None
    return _model_loader


