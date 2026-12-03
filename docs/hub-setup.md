# Project trên hub và hệ agent

Project `langgraph-agent-demo` trên https://agents.omelet.tech, đăng ký ngày 2026-12-03 từ harness này
(`evo-agents hub project register .`). Chủ project `maycuatroi1`, role admin, max level internal. Project chưa có
problem nào; Curator, cron và autonomy loop chưa bật.

## Agent

| Handle | Tên | Instruction | Giới hạn | Việc |
|---|---|---|---|---|
| `@lgd-lead` | Tech lead | `agents/lead.md` | project, runtime claude-code, không credential | Entry của system, chia bước, đánh dấu tiến độ |
| `@lgd-dev` | Developer | `agents/dev.md` | project, runtime claude-code, `github-app` và ba secret dưới đây | Viết code, mở và merge PR, deploy Dokploy |
| `@lgd-reviewer` | Reviewer | `agents/reviewer.md` | project, runtime claude-code, `github-app` | Review PR, chạy verify, kiểm URL thật |
| `@langgraph-agent-demo-orchestrator` | Orchestrator | (hub tạo) | mặc định | Theo dõi run lỗi, treo, lặp; nhận escalate |
| `@langgraph-agent-demo` | (agent mặc định) | (hub tạo) | mặc định | Không dùng trong system |

Sửa instruction: sửa file trong `agents/`, rồi `evo-agents hub agent edit <handle> --instructions-file agents/<file>.md`
và nâng `version` của node tương ứng trong `agents/system-delivery.yaml`.

## System `delivery`

`agents/system-delivery.yaml`, mặc định của project. Hub giữ bản gốc: sửa file rồi
`evo-agents hub system put agents/system-delivery.yaml`; lấy bản hub bằng
`evo-agents hub system export delivery -o agents/system-delivery.yaml`. Giới hạn: 60 USD và 60 run mỗi trace, 60 USD
mỗi ngày. Ops tắt.

Giao plan cho system: `evo-agents hub run plan agui-langgraph-demo --system delivery`.

Run chỉ có token GitHub khi agent cho phép credential `github-app` (token của GitHub App của hub). Không có nó,
`git push` và `gh` trong run báo chưa đăng nhập; worker chỉ đẩy nhánh `chat/<run>` khi run kết thúc. Lỗi này làm bước 1
nằm trên `chat/16594` thay vì nhánh của plan; từ 2026-12-03 16:10 UTC dev và reviewer ở version 2 có `github-app`.

## Account và secret

- Account pool `claude-main` (round-robin): hai account Claude của chủ project, gắn cho bốn agent
  trên. Chủ project chọn cả hai ngày 2026-12-03.
- Secret env của chủ project, project `langgraph-agent-demo`, chỉ cho pool `agent-lgd-dev`:
  `lgd-openrouter-api-key` (`OPENROUTER_API_KEY`, từ `evo cred get openrouter_api_key`), `lgd-dokploy-url`
  (`DOKPLOY_URL`) và `lgd-dokploy-api-key` (`DOKPLOY_API_KEY`). Key Dokploy có quyền trên cả tổ chức; chỉ dẫn của dev
  giới hạn nó vào project Dokploy `langgraph-agent-demo`.

## Worker

Mỗi agent một pool `agent-<handle>`, mỗi pool một node một slot trên `evo-worker-01` (user `evo`), cùng máy với
agent của các project khác:

| Agent | Node | Service |
|---|---|---|
| `@lgd-lead` | `agent-lgd-lead-evo-worker-01` (#76) | `evo-agents-worker-lgd-lead.service` |
| `@lgd-dev` | `agent-lgd-dev-evo-worker-01` (#77) | `evo-agents-worker-lgd-dev.service` |
| `@lgd-reviewer` | `agent-lgd-reviewer-evo-worker-01` (#78) | `evo-agents-worker-lgd-reviewer.service` |
| `@langgraph-agent-demo-orchestrator` | `agent-langgraph-agent-demo-orchestrator-evo-worker-01` (#79) | `evo-agents-worker-langgraph-agent-demo-orchestrator.service` |

State của node ở `~/.evo/worker-<handle>` trên máy đó.

Thêm node: `evo-agents worker pool token create agent-<handle> --hours 1 --max-uses 1 --json`, đưa token qua stdin
tới máy, chạy `evo-agents worker join --url https://agents.omelet.tech` với `EVO_JOIN_TOKEN` và
`EVO_WORKER_HOME=~/.evo/worker-<handle>`, rồi `evo-agents worker service install --agent <handle>`. Không in token.

## DNS

Hai bản ghi A DNS-only trong zone `omelet.tech` trên Cloudflare, tạo ngày 2026-12-03 theo lựa chọn của chủ project:
`langgraph-demo.omelet.tech` và `langgraph-demo-api.omelet.tech` trỏ về 103.214.9.103 (Dokploy).
