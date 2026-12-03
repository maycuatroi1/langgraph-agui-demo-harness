# Kiến trúc demo

Demo cho thấy một agent LangGraph nói chuyện với giao diện web qua giao thức AG-UI, đủ năm kiểu tương tác mà
AG-UI dojo trình diễn. Model là `qwen/qwen3.7-flash` trên OpenRouter.

## Thành phần

```
trình duyệt
   |  HTTP
web/  Next.js + CopilotKit (React UI, runtime ở /api/copilotkit)
   |  AG-UI qua HTTP + SSE, LangGraphHttpAgent của @ag-ui/langgraph
agent/  FastAPI + ag-ui-langgraph, mỗi graph một endpoint POST /agent/<name>
   |  OpenAI-compatible API
OpenRouter  model qwen/qwen3.7-flash
```

- `agent/`: Python 3.12, uv. Mỗi graph LangGraph bọc bằng `LangGraphAgent` và mở bằng `add_langgraph_fastapi_endpoint`
  ở path `/agent/<name>`. Model tạo bằng `ChatOpenAI(base_url=OPENROUTER_BASE_URL, api_key=OPENROUTER_API_KEY,
  model=OPENROUTER_MODEL)` từ `langchain-openai`. Thêm `GET /healthz` (không gọi model) cho Dokploy và smoke.
- `web/`: Next.js (App Router), pnpm. Route `/api/copilotkit` dựng `CopilotRuntime` với một `LangGraphHttpAgent` cho
  mỗi graph, URL lấy từ `AGENT_URL` (trong docker network là `http://agent:8000`). Mỗi tính năng một trang.
- `docker-compose.yml`: hai service `agent` (port 8000) và `web` (port 3000). Dokploy build từ repo app, nhánh `main`.

## Năm tính năng

| Graph (`/agent/<name>`) | Trang web | Kiểu AG-UI | Việc người dùng làm |
|---|---|---|---|
| `agentic_chat` | `/agentic-chat` | frontend tool | Chat; agent gọi tool `change_background` do web khai báo để đổi màu nền |
| `backend_tool_rendering` | `/backend-tool-rendering` | backend tool, render tool call | Hỏi thời tiết; tool `get_weather` chạy ở agent/ (Open-Meteo, không cần key), web vẽ thẻ thời tiết từ tool call |
| `human_in_the_loop` | `/human-in-the-loop` | interrupt | Agent đề xuất các bước, `interrupt()` dừng chờ người dùng chọn bước rồi chạy tiếp |
| `shared_state` | `/shared-state` | state chung hai chiều | Một công thức nấu ăn (tên, nguyên liệu, các bước) mà người dùng và agent cùng sửa |
| `agentic_generative_ui` | `/agentic-generative-ui` | state streaming | Agent làm một việc nhiều bước, web hiện tiến độ từng bước khi state đổi |

Trang chủ `/` liệt kê năm tính năng, mỗi mục một câu mô tả và link.

Mã tham khảo, cùng giấy phép MIT, nằm trong repo AG-UI (https://github.com/ag-ui-protocol/ag-ui):

- graph: `integrations/langgraph/python/examples/agents/<feature>/` và cách nối endpoint ở `agents/dojo.py`;
- trang web: `apps/dojo/src/app/[integrationId]/feature/(v1|v2)/<feature>/`, nối agent ở `apps/dojo/src/agents.ts`.

Port từ đó sang model OpenRouter thay vì `openai:gpt-4.1-mini`. Không chép phần dojo không cần (chọn integration,
menu nhiều framework, a2ui).

## Model và chi phí

`qwen/qwen3.7-flash` là model Qwen rẻ nhất trên OpenRouter có hỗ trợ tool calling khi tra ngày 2026-12-03
(`GET https://openrouter.ai/api/v1/models`): 0,03 USD mỗi 1M token vào, 0,13 USD mỗi 1M token ra, context 1M. Đổi
model chỉ cần đổi `OPENROUTER_MODEL` trên Dokploy. Tra lại giá trước khi đổi; model không có `tools` trong
`supported_parameters` sẽ làm hỏng bốn trong năm tính năng.

Bảo vệ key trên một demo công khai:

- `agent/` giới hạn số request mỗi IP mỗi phút (`RATE_LIMIT_PER_MINUTE`, mặc định 20) và đặt `max_tokens` cho model.
- Không log nội dung prompt hay key. Lỗi từ OpenRouter trả về client dưới dạng `RUN_ERROR` ngắn gọn.

## Kiểm thử

- Unit test của `agent/` dùng fake chat model (không gọi mạng): mỗi graph chạy được, endpoint trả chuỗi sự kiện
  AG-UI hợp lệ (`RUN_STARTED` ... `RUN_FINISHED`).
- `agent/scripts/smoke_agui.py --base-url URL`: gọi thật mỗi endpoint một lần với prompt ngắn, kiểm tra có
  `TEXT_MESSAGE_CONTENT` hoặc `TOOL_CALL_START` và kết thúc bằng `RUN_FINISHED`. Tốn vài trăm token mỗi lần chạy.
- `web/`: `pnpm lint`, `pnpm build`, và Playwright e2e mở năm trang trên một URL (`E2E_BASE_URL`), mỗi trang một
  kịch bản ngắn.
