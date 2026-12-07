# src/llm/ollama_client.py
"""
Ollama client for local LLM inference.
"""
import httpx
from typing import Optional, Generator
from dataclasses import dataclass
import json
import structlog

from src.config.settings import get_settings

logger = structlog.get_logger()


@dataclass
class GenerationResult:
    """Result from LLM generation."""
    answer: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int


class OllamaClient:
    """
    Client for Ollama local LLM server.
    
    Features:
    - Synchronous and streaming generation
    - Configurable parameters
    - Token counting
    """
    
    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ):
        settings = get_settings()
        self.base_url = base_url or settings.OLLAMA_BASE_URL
        self.model = model or settings.LLM_MODEL
        self.temperature = temperature or settings.LLM_TEMPERATURE
        self.max_tokens = max_tokens or settings.LLM_MAX_TOKENS
        
        self.client = httpx.Client(timeout=120.0)
        
        logger.info(
            "ollama_client_initialized",
            base_url=self.base_url,
            model=self.model
        )
    
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> GenerationResult:
        """
        Generate a response.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            temperature: Generation temperature
            max_tokens: Maximum tokens to generate
            
        Returns:
            GenerationResult with answer and metadata
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature or self.temperature,
                "num_predict": max_tokens or self.max_tokens,
            }
        }
        
        try:
            response = self.client.post(
                f"{self.base_url}/api/chat",
                json=payload
            )
            response.raise_for_status()
            
            data = response.json()
            
            return GenerationResult(
                answer=data["message"]["content"],
                model=self.model,
                prompt_tokens=data.get("prompt_eval_count", 0),
                completion_tokens=data.get("eval_count", 0),
                total_tokens=data.get("prompt_eval_count", 0) + data.get("eval_count", 0)
            )
        except httpx.HTTPError as e:
            logger.error("ollama_request_failed", error=str(e))
            raise
    
    def generate_stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Generator[str, None, None]:
        """
        Generate a streaming response.
        
        Yields:
            Text chunks as they are generated
        """
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": True,
            "options": {
                "temperature": temperature or self.temperature,
                "num_predict": max_tokens or self.max_tokens,
            }
        }
        
        try:
            with self.client.stream(
                "POST",
                f"{self.base_url}/api/chat",
                json=payload
            ) as response:
                response.raise_for_status()
                
                for line in response.iter_lines():
                    if line:
                        data = json.loads(line)
                        if "message" in data and "content" in data["message"]:
                            yield data["message"]["content"]
        except httpx.HTTPError as e:
            logger.error("ollama_stream_failed", error=str(e))
            raise
    
    def is_available(self) -> bool:
        """Check if Ollama server is available."""
        try:
            response = self.client.get(f"{self.base_url}/api/tags", timeout=5.0)
            return response.status_code == 200
        except:
            return False


# Singleton
_llm_client: Optional[OllamaClient] = None

def get_llm_client() -> OllamaClient:
    """Get or create LLM client instance."""
    global _llm_client
    if _llm_client is None:
        _llm_client = OllamaClient()
    return _llm_client