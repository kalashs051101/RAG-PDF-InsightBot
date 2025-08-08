# groq_llm.py
from typing import List, Optional, Mapping, Any
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, BaseMessage
from langchain_core.outputs import ChatResult, ChatGeneration
import requests
import os

class GroqChatLLM(BaseChatModel):
    model: str = "llama3-70b-8192"
    temperature: float = 0.5
    max_tokens: int = 512
    groq_api_key: Optional[str] = os.getenv("GROQ_API_KEY")
    groq_api_url: str = "https://api.groq.com/openai/v1/chat/completions"

    def _convert_messages(self, messages: List[BaseMessage]):
        converted = []
        for msg in messages:
            if isinstance(msg, HumanMessage):
                converted.append({"role": "user", "content": msg.content})
            elif isinstance(msg, AIMessage):
                converted.append({"role": "assistant", "content": msg.content})
            elif isinstance(msg, SystemMessage):
                converted.append({"role": "system", "content": msg.content})
        return converted

    def _generate(
        self,
        messages: List[BaseMessage],
        stop: Optional[List[str]] = None,
        run_manager: Optional[Any] = None,
        **kwargs: Any,
    ) -> ChatResult:
        payload = {
            "model": self.model,
            "messages": self._convert_messages(messages),
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        headers = {
            "Authorization": f"Bearer {self.groq_api_key}",
            "Content-Type": "application/json"
        }

        response = requests.post(self.groq_api_url, headers=headers, json=payload)

        if response.status_code != 200:
            raise Exception(f"GROQ API Error {response.status_code}: {response.text}")

        content = response.json()["choices"][0]["message"]["content"]
        ai_message = AIMessage(content=content)

        return ChatResult(
            generations=[ChatGeneration(message=ai_message)]
        )

    @property
    def _llm_type(self) -> str:
        return "groq-chat"

    def get_num_tokens(self, text: str) -> int:
        return len(text.split())
