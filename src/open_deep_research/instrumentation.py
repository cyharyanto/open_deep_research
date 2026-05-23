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

    class DeepResearcherIntrospectionCallbackHandler(IntrospectionCallbackHandler):
        def on_chat_model_start(self, serialized, messages, *, run_id, **kwargs):
            super().on_chat_model_start(
                serialized, messages, run_id=run_id, **kwargs
            )
            span = self._spans.get(str(run_id))
            provider = self._extract_provider(serialized)
            if span is not None and provider:
                span.set_attribute("gen_ai.provider.name", provider)

        def on_llm_start(self, serialized, prompts, *, run_id, **kwargs):
            super().on_llm_start(serialized, prompts, run_id=run_id, **kwargs)
            span = self._spans.get(str(run_id))
            provider = self._extract_provider(serialized)
            if span is not None and provider:
                span.set_attribute("gen_ai.provider.name", provider)

        def on_llm_end(self, response, *, run_id, **kwargs):
            span = self._spans.get(str(run_id))
            if span is not None:
                llm_output = getattr(response, "llm_output", None)
                if isinstance(llm_output, dict) and not (
                    llm_output.get("model") or llm_output.get("model_name")
                ):
                    request_model = span.attributes.get("gen_ai.request.model")
                    if request_model:
                        llm_output["model"] = request_model
            super().on_llm_end(response, run_id=run_id, **kwargs)

    return DeepResearcherIntrospectionCallbackHandler(service_name=SERVICE_NAME)


def _conversation_id(config: RunnableConfig | None) -> str | None:
    config = config or {}
    configurable = config.get("configurable", {}) or {}
    metadata = config.get("metadata", {}) or {}
    return (
        configurable.get("thread_id")
        or configurable.get("conversation_id")
        or metadata.get("thread_id")
        or metadata.get("gen_ai.conversation.id")
    )


def with_introspection_config(
    config: RunnableConfig,
    runtime_config: RunnableConfig | None,
    agent_name: str = DEFAULT_AGENT_NAME,
) -> RunnableConfig:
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
    conversation_id = _conversation_id(runtime_config)
    if conversation_id:
        metadata["gen_ai.conversation.id"] = conversation_id
        metadata["thread_id"] = conversation_id
    merged["metadata"] = metadata

    return merged
