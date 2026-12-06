"""The only file that talks to an LLM. Everything else calls complete().

Provider is chosen by LLM_PROVIDER (see app/config.py):
  bedrock   -> Claude on Amazon Bedrock, using whatever AWS credentials are present
               (the App Runner instance role when deployed, your profile locally)
  anthropic -> the Anthropic API, using ANTHROPIC_API_KEY

Prompts do not live here. Keep them in app/prompts.py (create on the day) so they
are easy to find and change.
"""
import os

from app import config


class LLMUnavailable(Exception):
    """Raised when no provider is configured or the call fails.
    Callers should catch this and degrade gracefully (the app must still run
    from the zip with no credentials)."""


def complete(prompt: str, system: str = "", max_tokens: int = 1024) -> str:
    try:
        if config.LLM_PROVIDER == "anthropic":
            return _anthropic(prompt, system, max_tokens)
        return _bedrock(prompt, system, max_tokens)
    except LLMUnavailable:
        raise
    except Exception as exc:  # missing creds, no network, throttling, ...
        raise LLMUnavailable(f"{config.LLM_PROVIDER}: {exc}") from exc


def _bedrock(prompt: str, system: str, max_tokens: int) -> str:
    import boto3

    client = boto3.client("bedrock-runtime", region_name=config.BEDROCK_REGION)
    kwargs = {
        "modelId": config.BEDROCK_MODEL_ID,
        "messages": [{"role": "user", "content": [{"text": prompt}]}],
        "inferenceConfig": {"maxTokens": max_tokens},
    }
    if system:
        kwargs["system"] = [{"text": system}]
    response = client.converse(**kwargs)
    return response["output"]["message"]["content"][0]["text"]


def _anthropic(prompt: str, system: str, max_tokens: int) -> str:
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise LLMUnavailable("ANTHROPIC_API_KEY is not set")
    import anthropic

    client = anthropic.Anthropic()
    kwargs = {
        "model": config.ANTHROPIC_MODEL,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        kwargs["system"] = system
    response = client.messages.create(**kwargs)
    return response.content[0].text
