"""LangChain instrumentation helpers for Introspection."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Any, Mapping

from langchain_core.runnables import RunnableConfig
from opentelemetry.trace import Span


def _as_dict(config: Mapping[str, Any] | RunnableConfig | None) -> dict[str, Any]:
    """Return a shallow copy of a runnable config-like mapping."""
    return dict(config or {})


def _conversation_id(runtime_config: Mapping[str, Any], metadata: Mapping[str, Any]) -> str | None:
    configurable = runtime_config.get("configurable") or {}
    if isinstance(configurable, Mapping) and configurable.get("thread_id"):
        return str(configurable["thread_id"])
    for key in ("thread_id", "gen_ai.conversation.id"):
        if metadata.get(key):
            return str(metadata[key])
    return None


def _patch_span_attributes(span: Span | None, metadata: Mapping[str, Any] | None) -> None:
    if span is None:
        return
    provider = span.attributes.get("gen_ai.system")
    if provider and "gen_ai.provider.name" not in span.attributes:
        span.set_attribute("gen_ai.provider.name", provider)
    agent_name = (metadata or {}).get("gen_ai.agent.name")
    if agent_name:
        span.set_attribute("gen_ai.agent.name", str(agent_name))


class DeepResearchIntrospectionCallbackHandler:
    """Compatibility shim for current Introspection span attributes."""

    def __new__(cls) -> Any:
        from introspection_sdk.processors.langchain_callback_handler import (
            IntrospectionCallbackHandler,
        )

        class _Handler(IntrospectionCallbackHandler):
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
                _patch_span_attributes(self._spans.get(str(run_id)), metadata)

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
                _patch_span_attributes(self._spans.get(str(run_id)), metadata)

        return _Handler()


@lru_cache(maxsize=1)
def _introspection_handler() -> Any | None:
    """Create the Introspection callback handler only when credentials exist."""
    if not os.environ.get("INTROSPECTION_TOKEN"):
        return None
    return DeepResearchIntrospectionCallbackHandler()


def with_introspection_config(
    runtime_config: RunnableConfig | Mapping[str, Any] | None,
    agent_name: str,
    model_config: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Merge Introspection callback and identity metadata into a model config."""
    runtime = _as_dict(runtime_config)
    merged = _as_dict(model_config)

    metadata = _as_dict(runtime.get("metadata"))
    metadata.update(_as_dict(merged.get("metadata")))

    conversation_id = _conversation_id(runtime, metadata)
    if conversation_id:
        metadata["gen_ai.conversation.id"] = conversation_id
        metadata["thread_id"] = conversation_id
    metadata["gen_ai.agent.name"] = agent_name
    merged["metadata"] = metadata

    runtime_callbacks = list(runtime.get("callbacks") or [])
    model_callbacks = list(merged.get("callbacks") or [])
    handler = _introspection_handler()
    callbacks = [*runtime_callbacks, *model_callbacks]
    if handler is not None and handler not in callbacks:
        callbacks.append(handler)
    if callbacks:
        merged["callbacks"] = callbacks

    runtime_tags = list(runtime.get("tags") or [])
    model_tags = list(merged.get("tags") or [])
    if runtime_tags or model_tags:
        merged["tags"] = [*runtime_tags, *model_tags]

    merged.setdefault("run_name", agent_name)
    return merged
