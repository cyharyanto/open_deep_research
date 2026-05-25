"""LangChain/LangGraph Introspection instrumentation helpers."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

from introspection_sdk.processors.langchain_callback_handler import (
    IntrospectionCallbackHandler,
)


class _OpenDeepResearchIntrospectionCallbackHandler(IntrospectionCallbackHandler):
    """Compatibility shim for SDK attributes needed by verification."""

    def _patch_span_attributes(self, run_id: Any, metadata: dict[str, Any] | None) -> None:
        span = self._spans.get(str(run_id))
        if span is None:
            return

        attributes = getattr(span, "attributes", None) or {}
        provider = attributes.get("gen_ai.system")
        if provider and not attributes.get("gen_ai.provider.name"):
            span.set_attribute("gen_ai.provider.name", provider)

        agent_name = (metadata or {}).get("gen_ai.agent.name")
        if agent_name:
            span.set_attribute("gen_ai.agent.name", str(agent_name))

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
        self._patch_span_attributes(run_id, metadata)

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
        self._patch_span_attributes(run_id, metadata)


@lru_cache(maxsize=1)
def _introspection_handler() -> IntrospectionCallbackHandler | None:
    """Return the cached SDK callback handler when credentials are configured."""
    if not os.environ.get("INTROSPECTION_TOKEN"):
        return None
    return _OpenDeepResearchIntrospectionCallbackHandler(
        service_name="open-deep-research"
    )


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
