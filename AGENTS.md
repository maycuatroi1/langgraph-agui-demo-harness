# langgraph-agent-demo-harness

Harness của cụm `langgraph-agent-demo`. Đọc `CLUSTER.md` trước.

- Code nằm ở `../langgraph-agent-demo` (https://github.com/maycuatroi1/langgraph-agent-demo, private, nhánh `main`).
  Repo này giữ bản đồ, seam, nơi deploy, chỉ dẫn agent và plan; không chép code của demo sang đây.
- Code của app đi qua nhánh và PR vào `main`. `main` của app bật autoDeploy trên Dokploy: merge là deploy, nên chỉ
  merge khi `uv run pytest`, `pnpm lint` và `pnpm build` đều qua.
- Harness này commit thẳng lên `main` của nó. Agent tự commit và push khi một phần việc xong và check qua. Chỉ commit
  file mình sửa.
- Plans nằm trên hub https://agents.omelet.tech (dự án `langgraph-agent-demo`). `plans/*/*.yaml` là bản sao chỉ đọc,
  không sửa tay. Ghi tiến độ bằng tool `plan_step`, `evo-agents worker step` trong plan run, hoặc
  `evo-agents hub plan step`; plan mới dùng `evo-agents hub plan put plans/active/<slug>.yaml`.
- Sửa `harness.yaml`, `contracts.yaml`, `knowledge.yaml`, `deployments.yaml` hay plan thì chạy
  `evo-agents harness validate .` và script của seam liên quan.
- Đổi một seam (`contracts.yaml`) thì sửa cả hai phía trong cùng đợt và chạy lệnh `verify` của nó.
- Secret (`OPENROUTER_API_KEY`, `DOKPLOY_API_KEY`) chỉ đến từ môi trường của run hoặc `evo cred`. Không in, không
  commit, không đưa vào chat, log, mô tả PR hay `deployments.yaml`.
- Trên Dokploy chỉ đụng project `langgraph-agent-demo`. Key Dokploy có quyền trên cả tổ chức.
- Tài liệu của harness viết tiếng Việt có dấu đầy đủ. Code, comment, README và commit của app viết tiếng Anh.
  Không dùng ký tự middle dot (U+00B7) làm dấu phân cách.
- Chỉ hỏi người dùng khi thật cần: hai hướng trái nhau mà code, plan hay lịch sử không cho biết bên nào đúng, việc cần
  tiền hay quyền mới (DNS, tài khoản), hoặc việc sẽ làm mất việc của người khác.
