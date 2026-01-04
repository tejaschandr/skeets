"""MLX model loading and inference."""
from mlx_lm import load, generate
from mlx_lm.sample_utils import make_sampler
from .config import DEFAULT_MODEL, DEFAULT_MAX_TOKENS, DEFAULT_TEMP


class ModelManager:
    """Handles MLX model loading and text generation."""

    def __init__(self, model_path: str = DEFAULT_MODEL):
        self.model_path = model_path
        self.model = None
        self.tokenizer = None

    def load(self):
        """Load model and tokenizer."""
        if self.model is None:
            self.model, self.tokenizer = load(self.model_path)
        return self

    def chat(
        self,
        messages: list[dict],
        max_tokens: int = DEFAULT_MAX_TOKENS,
        temp: float = DEFAULT_TEMP,
    ) -> str:
        """Generate a response from chat messages."""
        if self.model is None:
            self.load()

        prompt = self.tokenizer.apply_chat_template(
            messages,
            tokenize=False,
            add_generation_prompt=True,
        )

        sampler = make_sampler(temp=temp)

        response = generate(
            self.model,
            self.tokenizer,
            prompt=prompt,
            max_tokens=max_tokens,
            sampler=sampler,
            verbose=False,
        )

        return response.strip()