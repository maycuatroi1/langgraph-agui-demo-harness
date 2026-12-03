# Deploy lên Dokploy

Demo chạy trên Dokploy https://dokploy.omelet.tech (server chính, IP 103.214.9.103), project Dokploy
`langgraph-agent-demo`, environment `production`, một service compose build từ GitHub
`maycuatroi1/langgraph-agent-demo` nhánh `main`, file `./docker-compose.yml`, bật autoDeploy. URL thật ghi ở
`deployments.yaml`, không ghi ở đây.

## Biến môi trường

Bảng giữa hai marker là seam `runtime-env`: `scripts/check_env_contract.py` so nó với `.env.example` của repo app.
Thêm, bớt hay đổi tên biến thì sửa cả hai bên trong cùng đợt.

<!-- env-contract:start -->
| Biến | Service | Bắt buộc | Mặc định | Ý nghĩa |
|---|---|---|---|---|
| `OPENROUTER_API_KEY` | agent | có | | Key OpenRouter. Trên Dokploy lấy từ secret hub `lgd-openrouter-api-key` |
| `OPENROUTER_MODEL` | agent | không | `qwen/qwen3.7-flash` | Model của mọi graph |
| `OPENROUTER_BASE_URL` | agent | không | `https://openrouter.ai/api/v1` | Endpoint OpenAI-compatible |
| `MAX_TOKENS` | agent | không | `1024` | Trần token ra mỗi lần gọi model |
| `RATE_LIMIT_PER_MINUTE` | agent | không | `20` | Số request AG-UI mỗi IP mỗi phút |
| `AGENT_URL` | web | có | `http://agent:8000` | Gốc URL của agent/ mà runtime CopilotKit gọi |
| `COPILOTKIT_TELEMETRY_DISABLED` | web | không | `true` | Tắt telemetry ẩn danh của CopilotKit |
<!-- env-contract:end -->

## API của Dokploy

CLI `@dokploy/cli` 0.3.0 trả 400 cho `application one` và `compose one` trên panel này (bề mặt tRPC). Dùng REST:
`$DOKPLOY_URL/api/<router>.<procedure>`, header `x-api-key: $DOKPLOY_API_KEY`, GET với query cho thao tác đọc, POST
với JSON cho thao tác ghi. Trong run của agent, `DOKPLOY_URL` và `DOKPLOY_API_KEY` có sẵn trong môi trường (secret
hub). Không in giá trị của chúng.

```sh
api() { curl -fsS -H "x-api-key: $DOKPLOY_API_KEY" -H 'content-type: application/json' "$@"; }
api "$DOKPLOY_URL/api/project.all" | jq '.[] | select(.name=="langgraph-agent-demo")'
api -X POST "$DOKPLOY_URL/api/compose.deploy" -d '{"composeId":"<id>"}'
api -G "$DOKPLOY_URL/api/compose.one" --data-urlencode composeId=<id> | jq -r .composeStatus   # idle|running|done|error
```

Dựng lần đầu (bước deploy của plan làm, rồi ghi id vào `deployments.yaml`):

1. `project.create` với `{"name":"langgraph-agent-demo","description":"..."}`; lấy `environmentId` của environment
   `production` từ `project.one`.
2. `compose.create` với `{"name":"langgraph-agent-demo","environmentId":"...","composeType":"docker-compose"}`.
3. `compose.update` với `sourceType: "github"`, `githubId: "tlUbx_fWOl2CBfGKc--it"` (GitHub App
   Binhna-Dokploy-2025-07-12, thấy mọi repo của maycuatroi1), `owner: "maycuatroi1"`,
   `repository: "langgraph-agent-demo"`, `branch: "main"`, `composePath: "./docker-compose.yml"`, `autoDeploy: true`
   và `env` là các dòng `KEY=value` theo bảng trên.
4. Domain, hai host đã có bản ghi A (DNS-only) trên Cloudflare trỏ về 103.214.9.103 từ 2026-12-03:
   `domain.create` với `{"host":"langgraph-demo.omelet.tech","composeId":"...","serviceName":"web","port":3000,
   "https":true,"certificateType":"letsencrypt","domainType":"compose","path":"/"}`, và tương tự
   `langgraph-demo-api.omelet.tech` cho service `agent` port 8000 (endpoint AG-UI cho smoke và cho client ngoài).
5. `compose.deploy`, chờ `composeStatus` thành `done`, rồi kiểm tra `GET <web>/` và `GET <agent>/healthz`.

Không đụng project Dokploy nào khác: key này có quyền trên cả tổ chức.

## Domain

| Host | Service | Port |
|---|---|---|
| `langgraph-demo.omelet.tech` | web | 3000 |
| `langgraph-demo-api.omelet.tech` | agent | 8000 |

Bản ghi A nằm trong zone `omelet.tech` trên Cloudflare, tạo ngày 2026-12-03, comment `langgraph-agent-demo on
Dokploy`. Agent không có quyền DNS; thêm hay đổi host là việc của chủ project.
