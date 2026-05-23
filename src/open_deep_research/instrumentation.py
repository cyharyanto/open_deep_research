"""Introspection SDK integration for LangGraph model calls."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

from langchain_core.runnables import RunnableConfig


@lru_cache(maxsize=1)
def _introspection_handler():
    if not os.getenv("INTROSPECTION_TOKEN"):
        return None

    from introspection_sdk import IntrospectionCallbackHandler

    class DeepResearcherIntrospectionCallbackHandler(IntrospectionCallbackHandler):
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            super().__init__(*args, **kwargs)
            self._request_models: dict[str, str] = {}

        def on_chat_model_start(self, serialized, messages, *, run_id, **kwargs):
            super().on_chat_model_start(serialized, messages, run_id=run_id, **kwargs)
            span = self._spans.get(str(run_id))
            if span is None:
                return

            span.set_attribute("gen_ai.agent.name", "Deep Researcher")
            invocation_params = kwargs.get("invocation_params") or {}
            model = invocation_params.get("model") or invocation_params.get("model_name")
            if isinstance(model, str):
                self._request_models[str(run_id)] = model
                span.set_attribute("gen_ai.request.model", model)
            span.set_attribute("gen_ai.provider.name", self._provider_name(serialized, model))

        def on_llm_end(self, response, *, run_id, **kwargs):
            span = self._spans.get(str(run_id))
            model = self._request_models.pop(str(run_id), None)
            if span is not None and model:
                span.set_attribute("gen_ai.response.model", model)
            super().on_llm_end(response, run_id=run_id, **kwargs)

        def _provider_name(self, serialized: dict[str, Any], model: Any) -> str:
            provider = self._extract_provider(serialized)
            if provider:
                return provider
            if isinstance(model, str):
                model_lower = model.lower()
                if "claude" in model_lower:
                    return "anthropic"
                if "gpt" in model_lower or "openai" in model_lower:
                    return "openai"
                if "gemini" in model_lower:
                    return "google"
            return "langchain"

    return DeepResearcherIntrospectionCallbackHandler(service_name="open-deep-research")


def _conversation_id(config: RunnableConfig | None) -> str | None:
    if not config:
        return None

    configurable = config.get("configurable", {})
    metadata = config.get("metadata", {})
    return (
        configurable.get("thread_id")
        or configurable.get("conversation_id")
        or metadata.get("thread_id")
        or metadata.get("conversation_id")
    )


def with_introspection_config(
    runtime_config: RunnableConfig | None,
    agent_name: str,
    model_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Add Introspection callback, agent name, and thread identity to a LangChain config."""
    config = dict(model_config or {})
    metadata = dict(config.get("metadata") or {})

    conversation_id = _conversation_id(runtime_config)
    if conversation_id:
        metadata["gen_ai.conversation.id"] = conversation_id
        metadata.setdefault("thread_id", conversation_id)
    if metadata:
        config["metadata"] = metadata

    config["run_name"] = agent_name

    handler = _introspection_handler()
    runtime_callbacks = []
    if runtime_config:
        runtime_callbacks = list(runtime_config.get("callbacks") or [])

    callbacks = [*runtime_callbacks, *list(config.get("callbacks") or [])]
    if handler is not None:
        callbacks.append(handler)
    if callbacks:
        config["callbacks"] = callbacks

    return config
