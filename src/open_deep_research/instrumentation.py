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

    return IntrospectionCallbackHandler(service_name="open-deep-research")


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
