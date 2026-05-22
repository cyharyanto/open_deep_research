# Deep Researcher Introspection instrumentation plan

## Current gap

The LangGraph graph is compiled and exported without an Introspection callback, so Deep Researcher model calls do not emit Introspection `gen_ai.*` chat spans with the LangGraph thread id attached as the conversation id.

## Recommended implementation

1. Add `introspection-sdk` to the Python dependencies after confirming the supported Python floor remains aligned with the LangGraph server runtime.
2. Add a small `open_deep_research.instrumentation` module that constructs one long-lived `IntrospectionCallbackHandler(service_name="open-deep-research")` when Introspection credentials are configured.
3. Wrap the compiled `deep_researcher` graph with the callback at the LangGraph root boundary, keeping the graph importable when Introspection credentials are absent.
4. Preserve LangGraph `thread_id` propagation so the callback maps it to `gen_ai.conversation.id`.
5. Verify with a two-turn LangChain/LangGraph fixture against local fake OpenAI and OTLP receivers before merging.

## Verification plan

The verification fixture should assert that:

- the uninstrumented baseline emits zero Introspection chat spans;
- the instrumented graph emits chat spans carrying the required GenAI semantic attributes;
- `gen_ai.agent.name` is stable as `Deep Researcher` across both turns;
- `gen_ai.conversation.id` equals the supplied LangGraph thread id across both turns.

## Coverage notes

The first implementation pass should cover the compiled `Deep Researcher` graph used by LangGraph Studio/API. Follow-up work can decide whether legacy modules and offline evaluator LLM calls should be instrumented as separate systems or remain out of scope for production observability.
