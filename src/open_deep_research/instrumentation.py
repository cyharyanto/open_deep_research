"""Introspection instrumentation helpers for LangChain model calls."""

import os
from typing import Any

from introspection_sdk import IntrospectionCallbackHandler


class DeepResearcherIntrospectionCallbackHandler(IntrospectionCallbackHandler):
    """Patch SDK gaps on LangChain chat spans for Deep Researcher."""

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
        span = self._spans.get(str(run_id))
        if span is None:
            return

        provider = getattr(span, "attributes", {}).get("gen_ai.system")
        if provider:
            span.set_attribute("gen_ai.provider.name", provider)

        agent_name = (metadata or {}).get("gen_ai.agent.name")
        if agent_name:
            span.set_attribute("gen_ai.agent.name", agent_name)


_introspection_handler: DeepResearcherIntrospectionCallbackHandler | None = None


def get_introspection_handler() -> list[DeepResearcherIntrospectionCallbackHandler]:
    """Return the singleton Introspection callback when credentials are present."""
    global _introspection_handler

    if not os.environ.get("INTROSPECTION_TOKEN"):
        return []

    if _introspection_handler is None:
        _introspection_handler = DeepResearcherIntrospectionCallbackHandler(
            service_name="deep-researcher"
        )
    return [_introspection_handler]


def instrumented_config(
    config: dict[str, Any] | None,
    agent_name: str,
    base_config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Merge model config with Introspection callbacks and identity metadata."""
    runnable_config = config or {}
    merged = dict(base_config or {})

    callbacks = [*merged.get("callbacks", []), *runnable_config.get("callbacks", [])]
    callbacks.extend(get_introspection_handler())
    if callbacks:
        merged["callbacks"] = callbacks

    tags = [*merged.get("tags", []), *runnable_config.get("tags", [])]
    if tags:
        merged["tags"] = tags

    metadata = dict(runnable_config.get("metadata") or {})
    metadata.update(merged.get("metadata") or {})
    thread_id = (runnable_config.get("configurable") or {}).get("thread_id")
    if thread_id:
        metadata["gen_ai.conversation.id"] = thread_id
        metadata["thread_id"] = thread_id
    metadata["gen_ai.agent.name"] = agent_name
    merged["metadata"] = metadata

    return merged
