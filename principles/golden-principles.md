# Quy tắc vàng

Quy tắc học được khi làm, chưa có máy kiểm. Mỗi quy tắc ghi lý do và lần nó được rút ra.

1. Test không gọi OpenRouter. Unit test dùng fake chat model; chỉ smoke và e2e tốn token. Lý do: test chạy nhiều lần
   trong mỗi run của agent, và key là của chủ project.
2. Model đọc từ `OPENROUTER_MODEL`, không hardcode trong graph. Lý do: giá model đổi theo tuần, đổi model không nên
   cần một PR.
3. Một bước của plan xong khi lệnh `verify` của nó qua trên chính worktree đó, không phải khi code "trông đúng".
4. Bước deploy chỉ xong khi URL thật trả 200 và smoke AG-UI qua trên URL đó. `composeStatus: done` chưa đủ.
