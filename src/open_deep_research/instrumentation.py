"""Introspection instrumentation helpers for LangChain/LangGraph calls."""

import os
from functools import lru_cache
from typing import Any

from langchain_core.runnables import RunnableConfig

from introspection_sdk.processors.langchain_callback_handler import (
    IntrospectionCallbackHandler,
)


class DeepResearcherIntrospectionCallbackHandler(IntrospectionCallbackHandler):
    """Compatibility shim for required Deep Researcher chat attributes."""

    def _set_chat_compat_attrs(
        self,
        serialized: dict[str, Any],
        run_id: Any,
        metadata: dict[str, Any] | None,
    ) -> None:
        span = self._spans.get(str(run_id))
        if span is None:
            return

        provider = self._extract_provider(serialized)
        if provider:
            span.set_attribute("gen_ai.provider.name", provider)

        agent_name = (metadata or {}).get("gen_ai.agent.name")
        if agent_name:
            span.set_attribute("gen_ai.agent.name", agent_name)

    def on_chat_model_start(
        self,
        serialized: dict[str, Any],
        messages: list[list[Any]],
        *,
        run_id: Any,
        parent_run_id: Any | None = None,
        tags: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> None:
        super().on_chat_model_start(
            serialized,
            messages,
            run_id=run_id,
            parent_run_id=parent_run_id,
            tags=tags,
            metadata=metadata,
            **kwargs,
        )
        self._set_chat_compat_attrs(serialized, run_id, metadata)

    def on_llm_start(
        self,
        serialized: dict[str, Any],
        prompts: list[str],
        *,
        run_id: Any,
        parent_run_id: Any | None = None,
        tags: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
        **kwargs: Any,
    ) -> None:
        super().on_llm_start(
            serialized,
            prompts,
            run_id=run_id,
            parent_run_id=parent_run_id,
            tags=tags,
            metadata=metadata,
            **kwargs,
        )
        self._set_chat_compat_attrs(serialized, run_id, metadata)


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
    return DeepResearcherIntrospectionCallbackHandler()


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


def flush_introspection() -> None:
    """Flush buffered Introspection spans when the handler is initialized."""
    handler = _introspection_handler()
    if handler is not None:
        handler.force_flush()


def shutdown_introspection() -> None:
    """Shut down the shared Introspection handler when initialized."""
    handler = _introspection_handler()
    if handler is not None:
        handler.shutdown()
    _introspection_handler.cache_clear()
