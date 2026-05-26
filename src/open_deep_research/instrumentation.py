"""Introspection instrumentation helpers for LangChain/LangGraph calls."""

import os
from functools import lru_cache
from typing import Any

from langchain_core.runnables import RunnableConfig

from introspection_sdk.processors.langchain_callback_handler import (
    IntrospectionCallbackHandler,
)


def _conversation_id(run_config: RunnableConfig | None) -> str | None:
    """Extract the stable LangGraph thread id from runnable config."""
    if not run_config:
        return None

    metadata = run_config.get("metadata") or {}
    configurable = run_config.get("configurable") or {}
    return metadata.get("thread_id") or configurable.get("thread_id")


@lru_cache(maxsize=1)
def _introspection_handler() -> IntrospectionCallbackHandler | None:
    """Build the shared Introspection callback lazily when configured."""
    if not os.environ.get("INTROSPECTION_TOKEN"):
        return None
    return IntrospectionCallbackHandler()


def with_introspection_config(
    base_config: dict[str, Any] | None,
    run_config: RunnableConfig | None,
    agent_name: str,
) -> dict[str, Any]:
    """Merge Introspection callbacks and identity metadata into call config."""
    merged: dict[str, Any] = dict(base_config or {})

    callbacks = list(merged.get("callbacks") or [])
    handler = _introspection_handler()
    if handler is not None and handler not in callbacks:
        callbacks.append(handler)
    if callbacks:
        merged["callbacks"] = callbacks

    metadata = dict(merged.get("metadata") or {})
    conversation_id = _conversation_id(run_config)
    if conversation_id:
        metadata["thread_id"] = conversation_id
        metadata["gen_ai.conversation.id"] = conversation_id
    metadata["gen_ai.agent.name"] = agent_name
    merged["metadata"] = metadata

    return merged
