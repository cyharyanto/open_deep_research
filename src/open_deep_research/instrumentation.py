"""Introspection instrumentation helpers for LangChain/LangGraph calls."""

import os
from functools import lru_cache
from typing import Any, Mapping

from langchain_core.runnables import RunnableConfig


def _as_list(value: Any) -> list[Any]:
    """Normalize LangChain config values that may be singletons or lists."""
    if value is None:
        return []
    if isinstance(value, list):
        return list(value)
    return [value]


@lru_cache(maxsize=1)
def _get_introspection_callback() -> Any | None:
    """Build the Introspection callback lazily when credentials are present."""
    if not os.environ.get("INTROSPECTION_TOKEN"):
        return None

    try:
        from introspection_sdk.processors.langchain_callback_handler import (
            IntrospectionCallbackHandler,
        )
    except Exception:
        return None

    class _DeepResearchIntrospectionCallbackHandler(IntrospectionCallbackHandler):
        """Local shims for attributes not yet emitted directly by the SDK."""

        def _apply_span_shims(self, run_id: Any, metadata: dict[str, Any] | None) -> None:
            span = self._spans.get(str(run_id))
            if span is None:
                return

            if metadata and metadata.get("gen_ai.agent.name"):
                span.set_attribute("gen_ai.agent.name", str(metadata["gen_ai.agent.name"]))

            provider = getattr(span, "attributes", {}).get("gen_ai.system")
            if provider:
                span.set_attribute("gen_ai.provider.name", provider)

        def on_chat_model_start(self, serialized: dict[str, Any], messages: list[list[Any]], **kwargs: Any) -> None:
            super().on_chat_model_start(serialized, messages, **kwargs)
            self._apply_span_shims(kwargs.get("run_id"), kwargs.get("metadata"))

        def on_llm_start(self, serialized: dict[str, Any], prompts: list[str], **kwargs: Any) -> None:
            super().on_llm_start(serialized, prompts, **kwargs)
            self._apply_span_shims(kwargs.get("run_id"), kwargs.get("metadata"))

    try:
        return _DeepResearchIntrospectionCallbackHandler(service_name="deep-researcher")
    except Exception:
        return None


def with_introspection_config(
    runtime_config: RunnableConfig | None,
    agent_name: str,
    model_config: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Merge runtime/model config with Introspection callback and identity metadata."""
    merged: dict[str, Any] = dict(runtime_config or {})
    model_values = dict(model_config or {})

    configurable = dict(merged.get("configurable") or {})
    conversation_id = configurable.get("thread_id")

    metadata = dict(merged.get("metadata") or {})
    metadata.update(dict(model_values.pop("metadata", {}) or {}))
    if conversation_id is not None:
        metadata["gen_ai.conversation.id"] = str(conversation_id)
        metadata["thread_id"] = str(conversation_id)
    metadata["gen_ai.agent.name"] = agent_name

    callbacks = _as_list(merged.get("callbacks")) + _as_list(model_values.pop("callbacks", None))
    callback = _get_introspection_callback()
    if callback is not None and callback not in callbacks:
        callbacks.append(callback)

    tags = _as_list(merged.get("tags")) + _as_list(model_values.pop("tags", None))

    merged.update(model_values)
    merged["configurable"] = configurable
    merged["metadata"] = metadata
    merged["run_name"] = agent_name
    if callbacks:
        merged["callbacks"] = callbacks
    if tags:
        merged["tags"] = tags

    return merged
