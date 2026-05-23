"""Introspection SDK wiring for LangGraph/LangChain calls."""

from __future__ import annotations

import os
from typing import Any

from introspection_sdk import IntrospectionCallbackHandler
from langchain_core.runnables import RunnableConfig

_SERVICE_NAME = "open-deep-research"
_AGENT_NAME = "Deep Researcher"


class DeepResearcherIntrospectionCallbackHandler(IntrospectionCallbackHandler):
    def _create_child_span(self, name, run_id, parent_run_id=None):
        span = super()._create_child_span(name, run_id, parent_run_id)
        span.set_attribute("gen_ai.agent.name", _AGENT_NAME)
        return span

    def on_chat_model_start(self, serialized, messages, *, run_id, parent_run_id=None, tags=None, metadata=None, **kwargs):
        super().on_chat_model_start(
            serialized,
            messages,
            run_id=run_id,
            parent_run_id=parent_run_id,
            tags=tags,
            metadata=metadata,
            **kwargs,
        )
        span = self._spans.get(str(run_id))
        provider = self._extract_provider(serialized)
        if span is not None and provider:
            span.set_attribute("gen_ai.provider.name", provider)


_handler: IntrospectionCallbackHandler | None = None


def _get_handler() -> IntrospectionCallbackHandler | None:
    global _handler
    if _handler is not None:
        return _handler
    if not os.environ.get("INTROSPECTION_TOKEN"):
        return None
    _handler = DeepResearcherIntrospectionCallbackHandler(service_name=_SERVICE_NAME)
    return _handler


def _conversation_id(config: RunnableConfig | None) -> str | None:
    if not config:
        return None
    metadata = config.get("metadata") or {}
    for key in ("gen_ai.conversation.id", "thread_id"):
        value = metadata.get(key)
        if value:
            return str(value)
    configurable = config.get("configurable") or {}
    thread_id = configurable.get("thread_id")
    if thread_id:
        return str(thread_id)
    return None


def with_introspection(
    config: RunnableConfig | None,
    *,
    agent_name: str,
) -> RunnableConfig:
    merged: dict[str, Any] = dict(config or {})
    metadata = dict(merged.get("metadata") or {})
    conv_id = _conversation_id(config)
    if conv_id:
        metadata["gen_ai.conversation.id"] = conv_id
        metadata.setdefault("thread_id", conv_id)

    callbacks = list(merged.get("callbacks") or [])
    handler = _get_handler()
    if handler is not None and handler not in callbacks:
        callbacks.append(handler)

    merged["metadata"] = metadata
    merged["run_name"] = agent_name
    if callbacks:
        merged["callbacks"] = callbacks
    return merged
