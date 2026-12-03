# Demo report: AG-UI LangGraph demo (plan agui-langgraph-demo, step 7)

- date: 2026-12-04
- app main commit deployed: cf9b723 (maycuatroi1/langgraph-agent-demo, Dokploy compose Amq35P8URF3zf8ba-etI4, composeStatus done)
- model: qwen/qwen3.7-flash (OpenRouter)
- smoke: 5/5 passed
- e2e: 5 passed, 0 failed
- cost of the test pass: about 0.00005 USD (OpenRouter key usage went from 55.091478357 to 55.091526457 USD across the smoke and e2e runs; the key's usage counter may lag a few minutes and is shared with any other user of the key, so treat it as an estimate)

## Commands

- smoke: `cd agent && uv run python scripts/smoke_agui.py --base-url https://langgraph-demo-api.omelet.tech`
- e2e: `cd web && E2E_BASE_URL=https://langgraph-demo.omelet.tech pnpm test:e2e`

## Smoke output

```
PASS GET /healthz: HTTP 200
PASS POST /agent/agentic_chat: 24 events, text=True, tool_call=False, last=RUN_FINISHED, 2.5s
PASS POST /agent/backend_tool_rendering: 88 events, text=True, tool_call=True, last=RUN_FINISHED, 3.2s
PASS POST /agent/human_in_the_loop: 40 events, text=False, tool_call=True, last=RUN_FINISHED, 2.1s
PASS POST /agent/shared_state: 112 events, text=True, tool_call=True, last=RUN_FINISHED, 2.4s
PASS POST /agent/agentic_generative_ui: 111 events, text=True, tool_call=True, last=RUN_FINISHED, 13.2s
smoke: all passed
```

## E2E output

```
  ✓  1 [chromium] › e2e/agentic-chat.spec.ts:4:5 › agentic-chat: the agent changes the background colour (2.3s)
  ✓  2 [chromium] › e2e/agentic-generative-ui.spec.ts:4:5 › agentic-generative-ui: the agent's steps show as task progress (9.0s)
  ✓  3 [chromium] › e2e/backend-tool-rendering.spec.ts:4:5 › backend-tool-rendering: the get_weather result renders as a weather card (4.1s)
  ✓  4 [chromium] › e2e/human-in-the-loop.spec.ts:11:5 › human-in-the-loop: the user picks steps and the run goes on after confirming (4.8s)
  ✓  5 [chromium] › e2e/shared-state.spec.ts:4:5 › shared-state: the agent changes the recipe (6.2s)

  5 passed (26.8s)
```

## How to open each feature

| Feature | URL |
| --- | --- |
| Home (feature list) | https://langgraph-demo.omelet.tech/ |
| Agentic chat | https://langgraph-demo.omelet.tech/agentic-chat |
| Backend tool rendering | https://langgraph-demo.omelet.tech/backend-tool-rendering |
| Human in the loop | https://langgraph-demo.omelet.tech/human-in-the-loop |
| Shared state | https://langgraph-demo.omelet.tech/shared-state |
| Agentic generative UI | https://langgraph-demo.omelet.tech/agentic-generative-ui |
| Agent API health | https://langgraph-demo-api.omelet.tech/healthz |

The AG-UI endpoints are `POST https://langgraph-demo-api.omelet.tech/agent/<name>` for agentic_chat,
backend_tool_rendering, human_in_the_loop, shared_state and agentic_generative_ui (rate limit 20 requests per minute
per IP).
