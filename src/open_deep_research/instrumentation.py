"""LangChain/LangGraph Introspection instrumentation helpers."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

from introspection_sdk.processors.langchain_callback_handler import (
    IntrospectionCallbackHandler,
)


@lru_cache(maxsize=1)
def _introspection_handler() -> IntrospectionCallbackHandler | None:
    """Return the cached SDK callback handler when credentials are configured."""
    if not os.environ.get("INTROSPECTION_TOKEN"):
        return None
    return IntrospectionCallbackHandler(service_name="open-deep-research")


def _as_dict(config: Any) -> dict[str, Any]:
    return dict(config or {})


def _conversation_id(runtime_config: dict[str, Any]) -> str | None:
    configurable = _as_dict(runtime_config.get("configurable"))
    metadata = _as_dict(runtime_config.get("metadata"))
    return (
        configurable.get("thread_id")
        or metadata.get("thread_id")
        or metadata.get("gen_ai.conversation.id")
    )


def with_introspection_config(
    runtime_config: Any,
    agent_name: str,
    model_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Merge runtime identity and Introspection callbacks into a model config."""
    runtime = _as_dict(runtime_config)
    merged = _as_dict(model_config)

    metadata = {
        **_as_dict(runtime.get("metadata")),
        **_as_dict(merged.get("metadata")),
        "gen_ai.agent.name": agent_name,
    }
    conv_id = _conversation_id(runtime)
    if conv_id:
        metadata["gen_ai.conversation.id"] = str(conv_id)
        metadata["thread_id"] = str(conv_id)
    merged["metadata"] = metadata
    merged["run_name"] = agent_name

    callbacks = [
        *list(runtime.get("callbacks") or []),
        *list(merged.get("callbacks") or []),
    ]
    handler = _introspection_handler()
    if handler is not None and handler not in callbacks:
        callbacks.append(handler)
    if callbacks:
        merged["callbacks"] = callbacks

    return merged
