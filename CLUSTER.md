# Cụm langgraph-agent-demo

Demo LangGraph trên giao thức AG-UI, giao diện CopilotKit, model `qwen/qwen3.7-flash` qua OpenRouter, chạy trên
Dokploy https://dokploy.omelet.tech. Hub: https://agents.omelet.tech, project `langgraph-agent-demo`.

## Repo

| Repo | Path | Vai trò |
|---|---|---|
| `langgraph-agent-demo-harness` | `.` | Bản đồ, seam, nơi deploy, chỉ dẫn và system của agent, plan. Commit thẳng `main`. |
| `langgraph-agent-demo` | `../langgraph-agui-demo` | Code của demo: `agent/` (Python) và `web/` (Next.js). Qua nhánh và PR vào `main`; merge là deploy. |

Hai repo public trên GitHub: https://github.com/maycuatroi1/langgraph-agui-demo-harness và
https://github.com/maycuatroi1/langgraph-agui-demo.

## Đọc gì trước

- `docs/architecture.md`: thành phần, năm tính năng, model, cách kiểm thử.
- `docs/deploy.md`: biến môi trường (seam `runtime-env`) và cách gọi API Dokploy.
- `docs/hub-setup.md`: project trên hub, các agent, system `delivery`, worker, secret.
- `contracts.yaml`: ba seam và lệnh kiểm tra từng seam.
- `deployments.yaml`: URL thật của demo.
- `principles/golden-principles.md`: các quy tắc rút ra khi làm.

## Plan

Plans nằm trên hub; `plans/` chỉ là bản sao chỉ đọc. Plan `agui-langgraph-demo` (dựng demo từ repo trống tới bản
chạy trên Dokploy) đã xong ngày 2026-12-04, 7/7 bước, bằng chứng ở `docs/demo-report.md`. Đọc bằng `plan_show` hoặc
`evo-agents hub plan show agui-langgraph-demo`.

## Seam

| Seam | Chủ | Người dùng | Kiểm tra |
|---|---|---|---|
| `agui-endpoints` | app (`agent/`) | `web/`, smoke của harness | `agent/scripts/smoke_agui.py --base-url $DEMO_AGENT_URL` |
| `runtime-env` | harness (`docs/deploy.md`) | app (`.env.example`) | `python3 scripts/check_env_contract.py` |
| `deployment-registry` | harness (`deployments.yaml`) | app (README, e2e) | `python3 scripts/check_deployments.py` |

## Lệnh

```sh
evo-agents harness validate .                      # manifest, contracts, knowledge, plans
python3 scripts/check_env_contract.py              # seam runtime-env
python3 scripts/check_deployments.py [--live]      # seam deployment-registry; --live gọi URL thật
evo-agents hub project register .                  # sau khi sửa harness.yaml hay knowledge.yaml
evo-agents hub system put agents/system-delivery.yaml
evo-agents hub run plan agui-langgraph-demo --system delivery
```
