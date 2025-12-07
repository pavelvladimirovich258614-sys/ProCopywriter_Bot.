"""
Сервис для работы с Polza.ai API (OpenAI-compatible)
"""
import openai
from typing import Optional, List, Dict
import config


class PolzaService:
    def __init__(self):
        self.client = openai.AsyncOpenAI(
            api_key=config.POLZA_API_KEY,
            base_url=config.POLZA_BASE_URL
        )
        self.available_models: List[Dict] = []

    async def fetch_available_models(self) -> List[Dict]:
        """
        Получить список доступных моделей от Polza.ai
        """
        try:
            models_response = await self.client.models.list()
            self.available_models = [
                {"id": model.id, "name": model.id}
                for model in models_response.data
            ]
            return self.available_models
        except Exception as e:
            print(f"[ERROR] Failed to fetch models: {e}")
            return []

    def get_models_by_family(self, family: str) -> List[str]:
        """
        Получить модели по семейству (grok, claude, gpt, gemini)
        """
        if family not in config.MODEL_FAMILIES:
            return []

        keywords = config.MODEL_FAMILIES[family]["keywords"]
        matching_models = []

        for model in self.available_models:
            model_id = model["id"].lower()
            if any(keyword in model_id for keyword in keywords):
                matching_models.append(model["id"])

        # Если не нашли модели, вернуть модель по умолчанию
        if not matching_models:
            return [config.MODEL_FAMILIES[family]["default"]]

        return matching_models

    async def generate_text(
        self,
        prompt: str,
        model: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 2000
    ) -> Optional[str]:
        """
        Генерация текста через LLM
        """
        try:
            messages = []

            if system_prompt:
                messages.append({
                    "role": "system",
                    "content": system_prompt
                })

            messages.append({
                "role": "user",
                "content": prompt
            })

            response = await self.client.chat.completions.create(
                model=model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            print(f"[ERROR] Text generation failed: {e}")
            return f"[ERROR] Generation error: {str(e)}"

    async def write_post(self, topic: str, model: str) -> str:
        """Написать пост на заданную тему"""
        prompt = config.PROMPTS["write_post"].format(topic=topic)
        return await self.generate_text(prompt, model)

    async def improve_text(self, text: str, model: str) -> str:
        """Улучшить текст"""
        prompt = config.PROMPTS["improve_text"].format(text=text)
        return await self.generate_text(prompt, model)

    async def make_viral(self, text: str, model: str) -> str:
        """Сделать текст виральным"""
        prompt = config.PROMPTS["virality"].format(text=text)
        return await self.generate_text(prompt, model)

    async def fix_errors(self, text: str, model: str) -> str:
        """Исправить ошибки"""
        prompt = config.PROMPTS["fix_errors"].format(text=text)
        return await self.generate_text(prompt, model, temperature=0.3)

    async def shorten_text(self, text: str, model: str) -> str:
        """Сократить текст"""
        prompt = config.PROMPTS["shorten"].format(text=text)
        return await self.generate_text(prompt, model)

    async def expand_text(self, text: str, model: str) -> str:
        """Расширить текст"""
        prompt = config.PROMPTS["expand"].format(text=text)
        return await self.generate_text(prompt, model, max_tokens=3000)


# Глобальный экземпляр сервиса
polza_service = PolzaService()
