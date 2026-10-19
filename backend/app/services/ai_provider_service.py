"""
Serviço abstrato para múltiplos provedores de IA.
Permite trocar facilmente entre Groq, OpenAI, Anthropic, Google Gemini, etc.
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from enum import Enum
import os
import time
from app.core.config import settings
from app.services import ai_tokens


class AIProvider(str, Enum):
    """Provedores de IA disponíveis."""
    DEEPSEEK = "deepseek"
    GROQ = "groq"
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GEMINI = "gemini"
    OLLAMA = "ollama"  # Para modelos locais


class AIProviderService(ABC):
    """Interface abstrata para provedores de IA."""
    
    @abstractmethod
    def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        **kwargs
    ) -> str:
        """Gera texto usando o provedor de IA."""
        pass
    
    @abstractmethod
    def is_available(self) -> bool:
        """Verifica se o provedor está disponível e configurado."""
        pass
    
    @abstractmethod
    def get_provider_name(self) -> str:
        """Retorna o nome do provedor."""
        pass

    @property
    def model_name(self) -> str:
        """Modelo usado por padrão (entra na chave do cache de respostas)."""
        return ""


class DeepSeekProvider(AIProviderService):
    """Implementação do provedor DeepSeek (compatível com OpenAI API)."""
    
    def __init__(self):
        self.client = None
        self._initialize()
    
    def _initialize(self):
        """Inicializa o cliente DeepSeek."""
        try:
            api_key = getattr(settings, "DEEPSEEK_API_KEY", None) or os.getenv("DEEPSEEK_API_KEY")
            if not api_key or not api_key.strip():
                return
            
            self.api_key = api_key.strip()
            
            # DeepSeek usa API compatível com OpenAI
            try:
                from openai import OpenAI
                # Timeout configurável - padrão 180 segundos para respostas longas
                # Mas tentar otimizar para ser mais rápido
                timeout_seconds = int(os.getenv("DEEPSEEK_TIMEOUT", "180"))
                self.client = OpenAI(
                    api_key=self.api_key,
                    base_url="https://api.deepseek.com",
                    timeout=timeout_seconds,
                    max_retries=2  # Limitar retries para não demorar muito
                )
                self.timeout = timeout_seconds
            except ImportError:
                # Se openai não estiver instalado, usar requests diretamente
                self.client = None  # Será None, mas api_key está armazenado
                self.timeout = int(os.getenv("DEEPSEEK_TIMEOUT", "180"))
        except Exception as e:
            print(f"[AI Provider] Erro ao inicializar DeepSeek: {e}")
            self.client = None
            self.api_key = None
            self.timeout = 180
    
    def is_available(self) -> bool:
        """Verifica se DeepSeek está disponível."""
        return hasattr(self, 'api_key') and self.api_key is not None
    
    def get_provider_name(self) -> str:
        return "deepseek"
    
    def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        model: str = "deepseek-chat",
        **kwargs
    ) -> str:
        """Gera texto usando DeepSeek."""
        if not self.is_available():
            raise ValueError("DeepSeek não está disponível")
        
        try:
            # Se tem cliente OpenAI (preferido)
            if self.client is not None and hasattr(self.client, 'chat'):
                response = self.client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=temperature,
                    max_tokens=max_tokens,
                    top_p=kwargs.get("top_p", 0.9),
                    frequency_penalty=kwargs.get("frequency_penalty", 0.1),
                    presence_penalty=kwargs.get("presence_penalty", 0.1)
                )
                return response.choices[0].message.content
            else:
                # Usar requests diretamente (fallback se openai não estiver instalado)
                import requests
                headers = {
                    "Authorization": f"Bearer {self.api_key}",
                    "Content-Type": "application/json"
                }
                data = {
                    "model": model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    "temperature": temperature,
                    "max_tokens": max_tokens,
                    "top_p": kwargs.get("top_p", 0.9),
                    "frequency_penalty": kwargs.get("frequency_penalty", 0.1),
                    "presence_penalty": kwargs.get("presence_penalty", 0.1)
                }
                # Usar timeout configurável (padrão 180 segundos)
                timeout_seconds = getattr(self, 'timeout', 180) if hasattr(self, 'timeout') else int(os.getenv("DEEPSEEK_TIMEOUT", "180"))
                response = requests.post(
                    "https://api.deepseek.com/chat/completions",
                    headers=headers,
                    json=data,
                    timeout=timeout_seconds
                )
                response.raise_for_status()
                return response.json()["choices"][0]["message"]["content"]
        except Exception as e:
            raise Exception(f"Erro ao gerar texto com DeepSeek: {str(e)}")


class GroqProvider(AIProviderService):
    """Implementação do provedor Groq."""
    
    def __init__(self):
        self.client = None
        self._initialize()
    
    def _initialize(self):
        """Inicializa o cliente Groq."""
        try:
            api_key = settings.GROQ_API_KEY
            if not api_key or not api_key.strip():
                return
            
            from groq import Groq
            self.client = Groq(api_key=api_key.strip())
        except Exception as e:
            print(f"[AI Provider] Erro ao inicializar Groq: {e}")
            self.client = None
    
    def is_available(self) -> bool:
        """Verifica se Groq está disponível."""
        return self.client is not None
    
    def get_provider_name(self) -> str:
        return "groq"

    @property
    def model_name(self) -> str:
        return settings.GROQ_MODEL
    
    def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        model: Optional[str] = None,
        **kwargs
    ) -> str:
        """Gera texto usando Groq (modelo padrão: GROQ_MODEL)."""
        if not self.is_available():
            raise ValueError("Groq não está disponível")
        model = model or self.model_name
        
        try:
            chat_completion = self.client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature,
                max_tokens=max_tokens,
                top_p=kwargs.get("top_p", 0.9),
                frequency_penalty=kwargs.get("frequency_penalty", 0.1),
                presence_penalty=kwargs.get("presence_penalty", 0.1)
            )
            
            return chat_completion.choices[0].message.content
        except Exception as e:
            raise Exception(f"Erro ao gerar texto com Groq: {str(e)}")


class OpenAIProvider(AIProviderService):
    """Implementação do provedor OpenAI (modelo configurável em OPENAI_MODEL)."""

    # Modelos de raciocínio (o1/o3/o4/gpt-5...) só aceitam a temperatura padrão e não têm penalidades
    _REASONING_PREFIXES = ("o1", "o3", "o4", "gpt-5")

    def __init__(self, model: Optional[str] = None):
        self.client = None
        self._model = (model or "").strip() or None
        self._initialize()

    def _initialize(self):
        """Inicializa o cliente OpenAI."""
        try:
            api_key = getattr(settings, "OPENAI_API_KEY", None) or os.getenv("OPENAI_API_KEY")
            if not api_key or not api_key.strip():
                return

            from openai import OpenAI
            self.client = OpenAI(api_key=api_key.strip())
        except Exception as e:
            print(f"[AI Provider] Erro ao inicializar OpenAI: {e}")
            self.client = None

    def is_available(self) -> bool:
        """Verifica se OpenAI está disponível."""
        return self.client is not None

    def get_provider_name(self) -> str:
        return "openai"

    @property
    def model_name(self) -> str:
        return self._model or settings.OPENAI_MODEL

    @classmethod
    def _accepts_sampling_params(cls, model: str) -> bool:
        return not model.lower().startswith(cls._REASONING_PREFIXES)

    def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        model: Optional[str] = None,
        **kwargs
    ) -> str:
        """Gera texto com OPENAI_MODEL; se der erro ou vier vazio, tenta OPENAI_FALLBACK_MODEL."""
        if not self.is_available():
            raise ValueError("OpenAI não está disponível")
        model = model or self.model_name
        fallback = (settings.OPENAI_FALLBACK_MODEL or "").strip()
        if fallback == model and settings.OPENAI_MODEL != model:
            fallback = settings.OPENAI_MODEL  # o modelo dedicado falhou: volta ao modelo padrão
        if not fallback or fallback == model:
            return self._complete(model, system_prompt, user_prompt, temperature, max_tokens, **kwargs)

        try:
            text = self._complete(model, system_prompt, user_prompt, temperature, max_tokens, **kwargs)
            if text.strip():
                return text
            motivo = "resposta vazia"
        except Exception as e:
            motivo = str(e)[:200]
        print(f"[AI Provider] {model} não resolveu ({motivo}); tentando o reserva {fallback}")
        return self._complete(fallback, system_prompt, user_prompt, temperature, max_tokens, **kwargs)

    def _complete(self, model: str, system_prompt: str, user_prompt: str, temperature: float,
                  max_tokens: int, **kwargs) -> str:
        params: Dict[str, Any] = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            # max_tokens está obsoleto; max_completion_tokens vale para todos os modelos de chat atuais
            # (em modelos de raciocínio o limite também cobre os tokens de raciocínio)
            "max_completion_tokens": max_tokens,
        }
        if not self._accepts_sampling_params(model):
            # o raciocínio gasta parte do limite: sem folga o texto sai cortado ou vazio
            params["max_completion_tokens"] = max_tokens * 3
        if self._accepts_sampling_params(model):
            params.update(
                temperature=temperature,
                top_p=kwargs.get("top_p", 0.9),
                frequency_penalty=kwargs.get("frequency_penalty", 0.1),
                presence_penalty=kwargs.get("presence_penalty", 0.1),
            )

        started = time.monotonic()
        try:
            try:
                response = self.client.chat.completions.create(**params)
            except Exception as first_error:
                # Modelo novo que recusa algum parâmetro de amostragem: repete só com o essencial
                if not self._is_unsupported_parameter_error(first_error):
                    raise
                for key in ("temperature", "top_p", "frequency_penalty", "presence_penalty"):
                    params.pop(key, None)
                response = self.client.chat.completions.create(**params)
            ai_tokens.record(model, getattr(response, "usage", None), int((time.monotonic() - started) * 1000))
            return response.choices[0].message.content or ""
        except Exception as e:
            raise Exception(f"Erro ao gerar texto com OpenAI: {str(e)}")

    @staticmethod
    def _is_unsupported_parameter_error(error: Exception) -> bool:
        text = str(error).lower()
        return "unsupported" in text or "does not support" in text or "unrecognized request argument" in text


class AnthropicProvider(AIProviderService):
    """Implementação do provedor Anthropic (Claude)."""
    
    def __init__(self):
        self.client = None
        self._initialize()
    
    def _initialize(self):
        """Inicializa o cliente Anthropic."""
        try:
            api_key = getattr(settings, "ANTHROPIC_API_KEY", None) or os.getenv("ANTHROPIC_API_KEY")
            if not api_key or not api_key.strip():
                return
            
            from anthropic import Anthropic
            self.client = Anthropic(api_key=api_key.strip())
        except Exception as e:
            print(f"[AI Provider] Erro ao inicializar Anthropic: {e}")
            self.client = None
    
    def is_available(self) -> bool:
        """Verifica se Anthropic está disponível."""
        return self.client is not None
    
    def get_provider_name(self) -> str:
        return "anthropic"
    
    def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        model: str = "claude-3-5-sonnet-20241022",
        **kwargs
    ) -> str:
        """Gera texto usando Anthropic Claude."""
        if not self.is_available():
            raise ValueError("Anthropic não está disponível")
        
        try:
            message = self.client.messages.create(
                model=model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )
            
            return message.content[0].text
        except Exception as e:
            raise Exception(f"Erro ao gerar texto com Anthropic: {str(e)}")


class GeminiProvider(AIProviderService):
    """Implementação do provedor Google Gemini."""
    
    def __init__(self):
        self.client = None
        self._initialize()
    
    def _initialize(self):
        """Inicializa o cliente Gemini."""
        try:
            api_key = getattr(settings, "GEMINI_API_KEY", None) or os.getenv("GEMINI_API_KEY")
            if not api_key or not api_key.strip():
                return
            
            import google.generativeai as genai
            genai.configure(api_key=api_key.strip())
            self.client = genai.GenerativeModel('gemini-pro')
        except Exception as e:
            print(f"[AI Provider] Erro ao inicializar Gemini: {e}")
            self.client = None
    
    def is_available(self) -> bool:
        """Verifica se Gemini está disponível."""
        return self.client is not None
    
    def get_provider_name(self) -> str:
        return "gemini"
    
    def generate_text(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        model: str = "gemini-pro",
        **kwargs
    ) -> str:
        """Gera texto usando Google Gemini."""
        if not self.is_available():
            raise ValueError("Gemini não está disponível")
        
        try:
            # Gemini combina system e user prompt
            full_prompt = f"{system_prompt}\n\n{user_prompt}"
            
            generation_config = {
                "temperature": temperature,
                "max_output_tokens": max_tokens,
            }
            
            response = self.client.generate_content(
                full_prompt,
                generation_config=generation_config
            )
            
            return response.text
        except Exception as e:
            raise Exception(f"Erro ao gerar texto com Gemini: {str(e)}")


def reserve_model_for(provider: AIProviderService) -> Optional[str]:
    """Modelo de reserva da OpenAI para a última tentativa de textos que o Jev reprova (None se não se aplica)."""
    reserva = (settings.OPENAI_FALLBACK_MODEL or "").strip()
    if provider.get_provider_name() != "openai" or not reserva or reserva == provider.model_name:
        return None
    return reserva


def _resolve_provider(provider_name: Optional[str] = None) -> Optional[AIProviderService]:
    """
    Retorna o provedor de IA a usar.

    Ordem: o pedido explícito (provider_name) ou AI_PROVIDER; se ele não estiver disponível
    (sem chave), tenta os demais na ordem Groq, DeepSeek, OpenAI, Anthropic, Gemini.
    """
    registry = [
        ("groq", GroqProvider),
        ("deepseek", DeepSeekProvider),
        ("openai", OpenAIProvider),
        ("anthropic", AnthropicProvider),
        ("gemini", GeminiProvider),
    ]
    preferred = (provider_name or settings.AI_PROVIDER or "groq").strip().lower()
    ordered = [item for item in registry if item[0] == preferred] + [item for item in registry if item[0] != preferred]

    for name, provider_class in ordered:
        try:
            provider = provider_class()
            if provider.is_available():
                if name != preferred:
                    print(f"[AI Provider] '{preferred}' indisponível (sem chave?); usando '{name}'")
                else:
                    print(f"[AI Provider] Usando provedor: {name} ({provider.model_name or 'modelo padrão'})")
                return provider
        except Exception as e:
            print(f"[AI Provider] Erro ao inicializar {name}: {e}")

    print("[AI Provider] ⚠️ Nenhum provedor de IA disponível")
    return None


def get_ai_provider(provider_name: Optional[str] = None, use_cache: bool = True) -> Optional[AIProviderService]:
    """Provedor de IA configurado, com cache de respostas quando LLM_CACHE_ENABLED.

    `use_cache=False` ao atualizar uma interpretação salva: o mesmo prompt não pode devolver o texto antigo.
    """
    provider = _resolve_provider(provider_name)
    if provider is None:
        return provider
    provider = _metered(provider)
    if not use_cache or not settings.LLM_CACHE_ENABLED:
        return provider
    return _with_cache(provider)


def _metered(provider: AIProviderService) -> AIProviderService:
    """Conta a geração da requisição (cota do plano) quando a IA é chamada de verdade."""
    from app.services.ai_access import MeteredProvider
    return MeteredProvider(provider)


def _with_cache(provider: AIProviderService) -> AIProviderService:
    from datetime import timedelta
    from app.services.ai_cache import CachedAIProvider, SqlAlchemyCacheStore
    return CachedAIProvider(provider, SqlAlchemyCacheStore(), timedelta(days=settings.LLM_CACHE_TTL_DAYS))


def get_maps_ai_provider(use_cache: bool = True) -> Optional[AIProviderService]:
    """Provedor das interpretações dos mapas (natal, numerológico, revolução solar).

    Usa MAPS_AI_MODEL na OpenAI; sem o modelo configurado ou sem chave da OpenAI, cai no provedor padrão.
    `use_cache=False` ao atualizar uma interpretação: o mesmo prompt não pode devolver o texto antigo.
    """
    provider: Optional[AIProviderService] = None
    model = (settings.MAPS_AI_MODEL or "").strip()
    if model:
        candidate = OpenAIProvider(model=model)
        if candidate.is_available():
            print(f"[AI Provider] Mapas com {model}")
            provider = candidate
        else:
            print(f"[AI Provider] OpenAI indisponível para {model}; usando o provedor padrão nos mapas")
    provider = provider or _resolve_provider()
    if provider is None:
        return None
    provider = _metered(provider)
    return _with_cache(provider) if use_cache and settings.LLM_CACHE_ENABLED else provider


def get_available_providers() -> Dict[str, bool]:
    """Retorna um dicionário com os provedores disponíveis."""
    providers = {
        "deepseek": DeepSeekProvider(),
        "groq": GroqProvider(),
        "openai": OpenAIProvider(),
        "anthropic": AnthropicProvider(),
        "gemini": GeminiProvider(),
    }
    
    return {
        name: provider.is_available()
        for name, provider in providers.items()
    }

