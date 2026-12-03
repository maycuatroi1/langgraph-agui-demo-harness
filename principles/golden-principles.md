# Quy tắc vàng

Quy tắc học được khi làm, chưa có máy kiểm. Mỗi quy tắc ghi lý do và lần nó được rút ra.

1. Test không gọi OpenRouter. Unit test dùng fake chat model; chỉ smoke và e2e tốn token. Lý do: test chạy nhiều lần
   trong mỗi run của agent, và key là của chủ project.
2. Model đọc từ `OPENROUTER_MODEL`, không hardcode trong graph. Lý do: giá model đổi theo tuần, đổi model không nên
   cần một PR.
3. Một bước của plan xong khi lệnh `verify` của nó qua trên chính worktree đó, không phải khi code "trông đúng".
4. Bước deploy chỉ xong khi URL thật trả 200 và smoke AG-UI qua trên URL đó. `composeStatus: done` chưa đủ.
5. Agent nào cần push, mở hay merge PR phải cho phép credential `github-app`. Không có nó, `git push` và `gh` trong
   run báo chưa đăng nhập, và code chỉ nằm trên nhánh `chat/<run>` mà worker đẩy khi run kết thúc. Rút ra ngày
   2026-12-03: bước 1 và 2 của plan `agui-langgraph-demo` phải đưa sang nhánh của plan bằng tay.
6. Một trace ghim revision của system lúc nó mở, nên version agent mới chỉ có hiệu lực cho trace sau. Sửa agent giữa
   chừng thì nâng `version` trong `agents/system-delivery.yaml`, put, rồi hủy trace cũ và giao lại plan; các bước đã
   `done` giữ nguyên.
