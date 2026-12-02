# Làm chung repo STLab – 2 tài khoản Claude Pro

Quyết định Tuan 2026-12-02. Nghiên cứu nền: `docs/reports/claude-two-account-collaboration.md`.

## Phân vai
| Người | Vai | Tài khoản | Git |
|---|---|---|---|
| Tuan | **Làm chính** – quyết định thiết kế, số đo, an toàn; duyệt PR | Claude Pro riêng | commit thẳng `main` (sau `git pull --rebase`) |
| Chị Tuan | **Làm phụ** – việc Tuan giao (tài liệu, giáo án, dự án phụ, kiểm, in thử) | Claude Pro riêng | làm trên **nhánh** `chi/<viec>` → PR → Tuan duyệt rồi gộp |

- Mỗi người **chỉ dùng tài khoản Claude của mình**. Không dùng chung 1 tài khoản, không dùng tool/proxy xoay vòng tài
  khoản để né hạn mức (cấm theo điều khoản Anthropic – xem báo cáo mục điều khoản).
- Hạn mức Pro tính riêng từng người (giới hạn 5 giờ + tuần, dùng chung giữa claude.ai và Claude Code của người đó).

## Chia việc
- Bảng việc: `org/board.md` (TODO – tạo khi bắt đầu giao việc đầu tiên): mỗi dòng = việc, người làm, nhánh, trạng thái.
- Một việc chỉ một người sửa tại một lúc. Trước khi làm: `git pull --rebase`; xong: đẩy lên ngay, đừng giữ thay đổi lâu.
- **Khu chung** (sửa phải qua PR, Tuan duyệt, kể cả Tuan sửa lớn thì cũng làm nhánh): `CLAUDE.md`, `.claude/`
  (settings, rules), `custom/` (skill, agent, hook), `tools/`, `org/`, `studio/` (Toolhub), `community/links.tsv`, `pins.tsv`.
- Quyết định kỹ thuật (kích thước, khe, linh kiện, an toàn điện/pin) chỉ Tuan chốt; chị ghi `TODO` + mục
  "Câu hỏi chờ Tuan" trong README dự án.

## Quy tắc dùng chung nằm ở đâu
| Thứ | Chỗ | Lên git? |
|---|---|---|
| Quy tắc chung (cách trả lời, CAD, in, đặt tên) | `.claude/rules/stlab-shared-rules.md` | có |
| Quy ước workspace, phân việc model | `claude-workspace/CLAUDE.md`, `maker/CLAUDE.md`, CLAUDE.md từng dự án | có |
| Hook (hàng rào ghi file, log) | `.claude/settings.json` dùng `$CLAUDE_PROJECT_DIR` | có |
| Skill, agent STLab | `custom/skills/`, `custom/agents/` → symlink vào `~/.claude/` theo `community/links.tsv` | nguồn có, symlink không |
| Repo cộng đồng | clone lại theo `community/pins.tsv` | không |
| Memory của Claude | `~/.claude/projects/.../memory/` – **riêng từng máy** | không |

Memory không đồng bộ giữa 2 máy. Quy tắc nào cần cho cả 2 người → đưa vào `.claude/rules/` hoặc `CLAUDE.md` (qua PR).

## Cài máy cho chị (một lần)
1. Tuan mời chị làm collaborator repo GitHub (TODO: tên GitHub của chị).
2. Chị cài Git for Windows, Python 3 (+ `python -m pip install pyyaml`), VS Code + Claude Code; đăng nhập Claude Pro của chị.
3. Bật Windows **Developer Mode** (để tạo symlink).
4. Clone repo, đặt `git config user.name` / `user.email` của chị.
5. Trong Git Bash ở gốc repo: `bash claude-workspace/tools/setup/setup-machine.sh` (kiểm + clone cộng đồng + tạo symlink).
   Chỉ kiểm: thêm `--check`.
6. Mở VS Code ở gốc repo, chạy `claude`, gõ `/agents` để thấy agent STLab.

Công cụ chỉ có trên máy Tuan (không bắt buộc với chị): Bambu Studio CLI, SolidCraft, Blender, executor free
(`delegate.py`: Codex, OpenCode, agy…), máy chủ Cú Bông. Việc cần các công cụ đó → giao Tuan.

## Vòng PR mẫu
```bash
git switch -c chi/<viec>
# ... làm, kiểm ...
git push -u origin chi/<viec>
# mở PR trên GitHub, ghi: làm gì, kiểm gì, câu hỏi chờ Tuan
```
Tuan xem diff, góp ý trên PR, gộp. Sau khi gộp: `git switch main && git pull --rebase`.
