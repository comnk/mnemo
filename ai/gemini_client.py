import os
from collections.abc import Iterator

from dotenv import load_dotenv
from google import genai

load_dotenv()


class GeminiClient:
    """A conversation with a Gemini model.

    Each instance remembers its own chat history, so follow-up questions work.
    In Streamlit, keep one instance per user in st.session_state.
    """

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        system_instruction: str | None = None,
    ):
        api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.model = model or os.getenv("GEMINI_MODEL")

        if not api_key:
            raise ValueError("GEMINI_API_KEY is not set.")
        if not self.model:
            raise ValueError("GEMINI_MODEL is not set.")

        self.client = genai.Client(api_key=api_key)
        self.system_instruction = system_instruction
        self.previous_interaction_id: str | None = None

    def generate(self, prompt: str) -> str:
        """Send a prompt and return the whole reply."""
        interaction = self.client.interactions.create(**self._request(prompt))
        self.previous_interaction_id = interaction.id

        return interaction.output_text

    def stream(self, prompt: str) -> Iterator[str]:
        """Send a prompt and yield the reply as it arrives."""
        events = self.client.interactions.create(
            **self._request(prompt), stream=True
        )

        for event in events:
            if event.event_type == "step.delta" and event.delta.type == "text":
                yield event.delta.text

            elif event.event_type == "interaction.completed":
                self.previous_interaction_id = event.interaction.id

            elif event.event_type == "error":
                message = event.error.message if event.error else "Unknown error"
                raise RuntimeError(f"Gemini request failed: {message}")

    def reset(self) -> None:
        """Forget the conversation so far."""
        self.previous_interaction_id = None

    def _request(self, prompt: str) -> dict:
        request = {"model": self.model, "input": prompt}

        if self.system_instruction:
            request["system_instruction"] = self.system_instruction
        if self.previous_interaction_id:
            request["previous_interaction_id"] = self.previous_interaction_id

        return request
