"""Introspection SDK wiring for LangChain/LangGraph model calls."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

from langchain_core.runnables import RunnableConfig

SERVICE_NAME = "open-deep-research"
DEFAULT_AGENT_NAME = "Deep Researcher"


@lru_cache(maxsize=1)
def _introspection_callback() -> Any | None:
    if not os.environ.get("INTROSPECTION_TOKEN"):
        return None

    from introspection_sdk import IntrospectionCallbackHandler

    class DeepResearcherCallbackHandler(IntrospectionCallbackHandler):
        def on_chat_model_start(self, serialized, messages, *, run_id, **kwargs):
            super().on_chat_model_start(
                serialized, messages, run_id=run_id, **kwargs
            )
            span = self._spans.get(str(run_id))
            provider = self._extract_provider(serialized)
            if span is not None and provider:
                span.set_attribute("gen_ai.provider.name", provider)
            metadata = kwargs.get("metadata") or {}
            agent_name = metadata.get("gen_ai.agent.name")
            if span is not None and agent_name:
                span.set_attribute("gen_ai.agent.name", str(agent_name))

    return DeepResearcherCallbackHandler(service_name=SERVICE_NAME)


def _conversation_id(config: RunnableConfig | None) -> str | None:
    configurable = (config or {}).get("configurable", {})
    metadata = (config or {}).get("metadata", {})
    return (
        configurable.get("thread_id")
        or configurable.get("conversation_id")
        or metadata.get("gen_ai.conversation.id")
    )


def with_introspection_config(
    config: RunnableConfig,
    runtime_config: RunnableConfig | None,
    agent_name: str = DEFAULT_AGENT_NAME,
) -> RunnableConfig:
    """Attach the long-lived Introspection callback and identity metadata."""
    callback = _introspection_callback()
    if callback is None:
        return config

    merged: RunnableConfig = dict(config)
    callbacks = list(merged.get("callbacks", []))
    if callback not in callbacks:
        callbacks.append(callback)
    merged["callbacks"] = callbacks
    merged["run_name"] = agent_name

    metadata = dict(merged.get("metadata", {}))
    metadata["gen_ai.agent.name"] = agent_name
    conversation_id = _conversation_id(runtime_config)
    if conversation_id:
        metadata["gen_ai.conversation.id"] = conversation_id
    merged["metadata"] = metadata

    return merged
