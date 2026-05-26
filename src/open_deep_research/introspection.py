"""Introspection SDK integration helpers for the Deep Researcher graph."""

import os
from copy import deepcopy
from typing import Any

from introspection_sdk import IntrospectionCallbackHandler
from langchain_core.runnables import Runnable, RunnableConfig


class DeepResearcherIntrospectionCallbackHandler(IntrospectionCallbackHandler):
    """LangChain callback handler with Deep Researcher SDK stop-gaps."""

    def _set_provider_name(self, serialized: dict[str, Any], run_id: Any) -> None:
        span = self._spans.get(str(run_id))
        if span is None:
            return

        provider = self._extract_provider(serialized)
        if provider:
            span.set_attribute("gen_ai.provider.name", provider)

    def on_chat_model_start(
        self,
        serialized: dict[str, Any],
        messages: list[list[Any]],
        *,
        run_id: Any,
        **kwargs: Any,
    ) -> None:
        super().on_chat_model_start(
            serialized,
            messages,
            run_id=run_id,
            **kwargs,
        )
        self._set_provider_name(serialized, run_id)

    def on_llm_start(
        self,
        serialized: dict[str, Any],
        prompts: list[str],
        *,
        run_id: Any,
        **kwargs: Any,
    ) -> None:
        super().on_llm_start(
            serialized,
            prompts,
            run_id=run_id,
            **kwargs,
        )
        self._set_provider_name(serialized, run_id)


_handler: DeepResearcherIntrospectionCallbackHandler | None = None


def _get_introspection_handler() -> DeepResearcherIntrospectionCallbackHandler | None:
    """Build the singleton callback handler when instrumentation is configured."""
    global _handler
    if not os.environ.get("INTROSPECTION_TOKEN"):
        return None
    if _handler is None:
        _handler = DeepResearcherIntrospectionCallbackHandler()
    return _handler


def with_introspection_callbacks(runnable: Runnable) -> Runnable:
    """Attach Introspection callbacks to the exported LangGraph runnable."""
    handler = _get_introspection_handler()
    if handler is None:
        return runnable
    return runnable.with_config({"callbacks": [handler]})


def with_conversation_metadata(config: RunnableConfig | None) -> RunnableConfig | None:
    """Copy LangGraph thread identity into metadata read by the SDK handler."""
    if config is None:
        return None

    updated = deepcopy(config)
    configurable = updated.get("configurable") or {}
    thread_id = configurable.get("thread_id")
    if thread_id is None:
        return updated

    metadata = dict(updated.get("metadata") or {})
    metadata.setdefault("gen_ai.conversation.id", str(thread_id))
    updated["metadata"] = metadata
    return updated
