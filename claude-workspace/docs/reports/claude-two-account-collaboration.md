# Hai người, hai tài khoản Claude Pro, cùng làm chung repo STLab

*Báo cáo nghiên cứu, 2026-12-02. Bối cảnh: Tuan và chị của Tuan, mỗi người một tài khoản **Claude Pro cá nhân** (không mua gói Team/Enterprise), cùng làm nhiều dự án song song trong repo `d:\04_Stlab\04_STLAB_Toolhub` (GitHub `STLAB_Toolhub`). Nguồn: docs chính chủ (code.claude.com, support.claude.com, claude.com, anthropic.com/legal) đọc ngày 2026-12-02, số sao GitHub lấy qua API cùng ngày. Báo cáo, chưa đổi cấu hình gì.*

**Tóm tắt.** Với 2 acc Pro, **chỗ làm chung là git + GitHub**, không phải claude.ai. Mỗi người chạy Claude Code trên máy mình bằng acc mình. Repo chung mang theo `CLAUDE.md`, `.claude/settings.json`, skills và subagents, nên Claude ở hai máy làm theo cùng một luật. claude.ai giữa hai acc Pro cá nhân chỉ chia sẻ được: **artifact** (mời bằng email, có quyền "Can edit", đang beta), link chat/phiên chỉ đọc, và **Claude Docs** (người được mời dùng Claude của chính họ để sửa). **Không chia sẻ được Project** trên claude.ai (chỉ có ở Team/Enterprise). Agent teams, cross-session messaging và Remote Control đều chỉ chạy **trong một tài khoản**, nên không dùng để nối hai người. GitHub Actions `@claude` chạy được với Pro mà **không cần API key** (dùng `CLAUDE_CODE_OAUTH_TOKEN`), nhưng token gắn với gói của người tạo ra nó. Về điều khoản: **mỗi người dùng acc của mình là hợp lệ**. Dùng chung một acc thì bị cấm rõ ràng. Công cụ "gộp/xoay vòng nhiều acc để né hạn mức" đi ngược Usage Policy và quy định xác thực của Claude Code, **không dùng**.

Việc phải sửa trước tiên trong repo (mục 4.1): hiện **phần lớn "luật" STLab nằm ở chỗ chị không có**. Auto memory (`~/.claude/projects/.../memory/`, khoảng 70 mục) là dữ liệu chỉ có trên máy Tuan. 5 subagent nằm ở `~/.claude/agents/`, skills là symlink trong `~/.claude/skills/`, còn hook trong `.claude/settings.json` lại trỏ đường dẫn tuyệt đối `D:/04_Stlab/...`.

---

## 1. Tính năng chính thức của Anthropic: với 2 acc Pro thì làm được gì

### 1.1 Gói và hạn mức (số kiểm ngày 2026-12-02)

| Gói | Giá | Ghi chú |
|---|---|---|
| **Pro** (đang dùng, 2 acc) | US$20/tháng nếu trả theo tháng; US$17/tháng nếu trả theo năm (US$200 trả trước) | Có Claude Code ([claude.com/pricing](https://claude.com/pricing)) |
| Team (chỉ để so sánh) | Standard seat US$25/tháng (theo tháng) hoặc US$20 (theo năm); "For teams of 2 to 150" | 2 người × US$25 = US$50/tháng, so với 2 × Pro = US$40/tháng ([pricing](https://claude.com/pricing)) |
| Enterprise | "US$20/seat/month + tax, billed annually, 20 seat minimum" + phí dùng theo giá API | Không phù hợp |

**Hạn mức Pro tính riêng từng người**: "Pro plans have a five-hour limit and a weekly usage limit that applies across all models" ([What is the Pro plan](https://support.claude.com/en/articles/8325606-what-is-the-pro-plan)). Hạn mức dùng chung giữa claude.ai và Claude Code: "These limits are shared across Claude and Claude Code, meaning all activity in both tools counts against the same limits" ([Using Claude Code with your Pro or Max plan](https://support.claude.com/en/articles/11145838-using-claude-code-with-your-pro-or-max-plan)). Hết hạn mức thì đợi reset hoặc bật **usage credits** (trả thêm) ([cùng nguồn](https://support.claude.com/en/articles/11145838-using-claude-code-with-your-pro-or-max-plan)). Cloud session cũng trừ vào hạn mức đó: "cloud sessions share rate limits with all other Claude and Claude Code usage within your account" ([Claude Code in the cloud](https://code.claude.com/docs/en/claude-code-on-the-web.md)). Mỗi người tiêu hạn mức của mình, nên việc chị làm không ăn vào phần của Tuan, và ngược lại.

### 1.2 claude.ai: chia sẻ giữa hai acc Pro cá nhân

| Tính năng | Với 2 acc Pro | Nguồn |
|---|---|---|
| **Projects (classic) chia sẻ, quyền view/edit** | **Không có.** Mục "Collaboration and sharing (Team and Enterprise plans only)". Projects bản mới (beta) thì "can't be shared with other members" | [What are projects?](https://support.claude.com/en/articles/9517075-what-are-projects) |
| **Artifact: mời người cụ thể bằng email** | **Có (beta)**, quyền "Can view" / "Commenter" / "Can edit". Pro: "Only you" hoặc "Anyone with the link. To give specific people access, invite them by email." Người được mời phải có tài khoản Claude đúng email đó | [Share artifacts](https://support.claude.com/en/articles/9547008) |
| Artifact: người được mời có quyền edit | Sửa được, nhưng "Parts of the artifact that use Claude or your connectors don't work for them" và "can't delete the artifact" | [Share artifacts](https://support.claude.com/en/articles/9547008) |
| **Claude Docs** (tài liệu sống) | Người được mời "can ask their own Claude to work on it", tức chị dùng Claude của chị (hạn mức của chị) để sửa doc của Tuan | [Share artifacts](https://support.claude.com/en/articles/9547008) |
| Artifact có lưu dữ liệu chung (shared storage) | Có trên Pro: "Shared storage: Everyone sees and works with the same data" (giới hạn 100 MB / 25.000 bản ghi) | [What are artifacts](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them) |
| Chia sẻ chat | Link snapshot chỉ đọc: "anyone with the link can view the chat snapshot" | [Share and unshare chats](https://support.claude.com/en/articles/10593882-share-and-unshare-chats) |

**Lưu ý mâu thuẫn tài liệu:** trang Claude Code [Artifacts](https://code.claude.com/docs/en/artifacts.md) ghi "On Team and Enterprise plans, you can also make someone an editor", còn trang support [Share artifacts](https://support.claude.com/en/articles/9547008) cho Pro mời bằng email với "Can edit" (beta). TODO: thử thật một lần (Tuan mời email chị vào một artifact, xem có lựa chọn "Can edit" không).

Ứng dụng cho STLab: bảng việc chung / ảnh duyệt / báo cáo có thể làm thành artifact rồi mời chị "Can edit". Nhưng **nguồn sự thật vẫn là repo**, artifact chỉ để xem và góp ý.

### 1.3 Claude Code: thứ dùng chung được qua git

| Thành phần | Dùng chung qua git? | Nguồn |
|---|---|---|
| `./CLAUDE.md` (hoặc `./.claude/CLAUDE.md`) | **Có**: "Team-shared instructions… Team members via source control" | [Memory](https://code.claude.com/docs/en/memory.md) |
| `CLAUDE.local.md` | Không, riêng mỗi người ("add to `.gitignore`"). Repo đã ignore sẵn | [Memory](https://code.claude.com/docs/en/memory.md) |
| `~/.claude/CLAUDE.md` | Không, riêng máy | [Memory](https://code.claude.com/docs/en/memory.md) |
| **Auto memory** | **Không**: "Auto memory is machine-local… Files are not shared across machines or cloud environments" (`~/.claude/projects/<project>/memory/`) | [Memory](https://code.claude.com/docs/en/memory.md) |
| `.claude/settings.json` | **Có**: "In a git repository, commit it so teammates get it" | [Settings](https://code.claude.com/docs/en/settings.md) |
| `.claude/settings.local.json` | Không: "You, in this one project only… keeps it out of git" | [Settings](https://code.claude.com/docs/en/settings.md) |
| `.claude/skills/`, `.claude/agents/` của dự án | Có (thư mục dự án). `~/.claude/agents/` thì "available in every project on your machine", tức chỉ máy đó | [Sub-agents](https://code.claude.com/docs/en/sub-agents.md), [Skills](https://code.claude.com/docs/en/skills.md) |
| Hook dùng đường dẫn dự án | Docs dùng `${CLAUDE_PROJECT_DIR}/.claude/hooks/...` để chạy được trên mọi máy | [Hooks](https://code.claude.com/docs/en/hooks.md) |

Chú ý: một số khóa trong `.claude/settings.json` (`permissions.allow`, phần lớn `env`) chỉ có hiệu lực **sau khi từng người trust thư mục**, còn `deny` và `ask` có hiệu lực ngay ([Settings](https://code.claude.com/docs/en/settings.md)).

### 1.4 Claude Code: tính năng song song và liên phiên (giới hạn trong một tài khoản)

| Tính năng | Nối được 2 người? | Nguồn, trích |
|---|---|---|
| **Git worktree** (`claude --worktree <tên>`) | Mỗi người tự dùng trên máy mình | Tạo worktree ở `.claude/worktrees/<name>/`, nhánh `worktree-<name>` ([Worktrees](https://code.claude.com/docs/en/worktrees.md)) |
| **Subagents** | Không, trong 1 phiên | [Sub-agents](https://code.claude.com/docs/en/sub-agents.md) |
| **Agent teams** | **Không**. Thử nghiệm, tắt mặc định (`CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`); "One team per session… You can't… share a team across sessions"; tốn "significantly more tokens" | [Agent teams](https://code.claude.com/docs/en/agent-teams.md) |
| **Cross-session messaging** (`SendMessage`, `/list-agents`) | **Không**: "Let Claude list and message *your* other Claude Code sessions"; máy khác hoặc cloud chỉ tới được phiên **của bạn** qua Remote Control | [Cross-session messaging](https://code.claude.com/docs/en/cross-session-messaging.md) |
| **Remote Control** | Không: dùng để tự điều khiển phiên của mình từ điện thoại hoặc trình duyệt. "available on Pro, Max, Ultra, Team, and Enterprise plans. API keys are not supported" | [Remote Control](https://code.claude.com/docs/en/remote-control.md) |
| **Share session** (cloud/Remote Control) | **Chỉ đọc**. Trên Pro: "anyone who has the link and is signed in to claude.ai may be able to open a session you share"; người xem thấy cả file, lệnh, **và cả key/token nếu có trong phiên** | [Share sessions](https://code.claude.com/docs/en/share-sessions.md) |
| **Cloud sessions** (claude.ai/code, `claude --cloud`) | Mỗi người chạy bằng acc của mình; "Cloud sessions are available on Pro…"; teleport về máy thì phải "Same account" | [Cloud](https://code.claude.com/docs/en/claude-code-on-the-web.md) |
| **Code Review** tự động trên PR | Không với Pro: "For Team and Enterprise plans" | [Docs index](https://code.claude.com/docs/llms.txt) |

### 1.5 GitHub Actions `@claude` với Pro

- **Chạy được với Pro, không cần API key**: secret `CLAUDE_CODE_OAUTH_TOKEN` là "an OAuth token that authenticates with your Claude subscription, available on Pro, Max, Ultra, Team, and Enterprise plans. Generate one by running `claude setup-token` locally." Lệnh `/install-github-app` cũng cho chọn "a long-lived token with your Claude subscription" ([GitHub Actions](https://code.claude.com/docs/en/github-actions.md)).
- Chi phí: "If you authenticate with an OAuth token, runs use your Claude subscription instead of API billing", và tốn thêm phút GitHub Actions ([cùng nguồn](https://code.claude.com/docs/en/github-actions.md)).
- **Token gắn với một người**: "an OAuth token is tied to the subscription of the person who ran `claude setup-token`" ([cùng nguồn](https://code.claude.com/docs/en/github-actions.md)). Nếu chị gõ `@claude` mà workflow dùng token của Tuan thì lượt đó **trừ vào hạn mức Pro của Tuan**. Theo Consumer Terms ("may not make your Account available to anyone else"), cách an toàn là **mỗi người một secret**: workflow chọn `CLAUDE_CODE_OAUTH_TOKEN_TUAN` hoặc `CLAUDE_CODE_OAUTH_TOKEN_CHI` theo `github.actor`. TODO: Anthropic chưa có câu nào nói rõ trường hợp này; nếu muốn chắc tuyệt đối thì hỏi support.
- Ai được gọi: "the triggering user must have write access to the repository", nên chị phải là collaborator có quyền write trên repo GitHub ([cùng nguồn](https://code.claude.com/docs/en/github-actions.md)).
- Repo dùng `anthropics/claude-code-action@v1` (MIT, 10.165 sao, push 2026-12-01).

Đánh giá cho STLab: **chưa cần ngay**. Cả hai đều có Claude Code trên máy, mà phần lớn việc STLab (CAD, nạp firmware, cắt lớp) cần phần cứng và công cụ trên máy Windows. Runner Ubuntu của Actions không có những thứ đó. `@claude` chỉ hữu ích cho việc review chéo PR, hoặc sửa tài liệu/Toolhub khi không ngồi máy.

---

## 2. Dự án cộng đồng (đọc từ GitHub API ngày 2026-12-02)

Tiêu chí: còn cập nhật trong khoảng 3 tháng gần đây, chạy được với Claude Code đăng nhập Pro, có ích cho **2 người trên 1 repo**. License chỉ ghi chú, không loại (dự án phi thương mại).

| Repo | Sao | Push gần nhất | License | Làm gì | Hợp với STLab? |
|---|---|---|---|---|---|
| [MrLesk/Backlog.md](https://github.com/MrLesk/Backlog.md) | 7.553 | 2026-12-02 | MIT | Task/kanban dạng file Markdown **nằm trong git**, cho người + AI agent | **Tốt nhất cho 2 người**: bảng việc đi theo commit, không cần server. Cần đổi thói quen ghi việc |
| [gastownhall/beads](https://github.com/gastownhall/beads) (trước là steveyegge/beads) | 29.301 | 2026-12-01 | MIT | Issue tracker cho coding agent, lưu trong git | Mạnh cho agent nhớ việc; phức tạp hơn Backlog.md |
| [BloopAI/vibe-kanban](https://github.com/BloopAI/vibe-kanban) | 28.885 | 2026-12-01 | Apache-2.0 | Kanban giao việc cho nhiều agent, mỗi task một worktree | Hợp **một người** chạy nhiều phiên song song; không phải công cụ cho 2 người |
| [smtg-ai/claude-squad](https://github.com/smtg-ai/claude-squad) | 8.910 | 2026-11-13 | AGPL-3.0 | Quản lý nhiều phiên agent trong terminal + worktree | Dựa vào tmux, trên Windows phải dùng WSL (TODO: kiểm). Hợp cá nhân |
| [kbwo/ccmanager](https://github.com/kbwo/ccmanager) | 1.281 | 2026-10-27 | MIT | Quản lý phiên + worktree, không cần tmux | Nhẹ, dùng cá nhân |
| [eyaltoledano/claude-task-master](https://github.com/eyaltoledano/claude-task-master) | 28.590 | 2026-12-02 | NOASSERTION (xem file license) | Chia PRD thành task, MCP | Nặng; STLab đã có spec + gate riêng |
| [basicmachines-co/basic-memory](https://github.com/basicmachines-co/basic-memory) | 4.807 | 2026-12-02 | AGPL-3.0 | MCP bộ nhớ dạng Markdown | Bỏ qua: dùng file Markdown trong repo là đủ (mục 4.1) |
| [ruvnet/ruflo](https://github.com/ruvnet/ruflo) (trước là claude-flow) | 82.766 | 2026-12-02 | MIT | Swarm nhiều agent | Đã có báo cáo `agent-orchestration-ai-memory-ruflo.md`; quá nặng cho 2 người |
| [stravu/crystal](https://github.com/stravu/crystal) | 3.129 | 2026-02-26 | MIT | Nhiều phiên song song | **Loại**: không cập nhật từ 02/2026, đã đổi thành Nimbalyst |
| [tombii/better-ccflare](https://github.com/tombii/better-ccflare) | 284 | 2026-12-01 | MIT | Proxy "load balancing across multiple accounts… Never Hit Rate Limits Again" | **KHÔNG DÙNG**: đúng loại công cụ xoay vòng acc để né hạn mức (mục 3) |

Không tìm thấy công cụ cộng đồng nào chuyên phối hợp **hai người, hai acc Claude** mà tốt hơn git + bảng việc trong repo. Cái gọi là "multi-agent" trong cộng đồng gần như đều là một người chạy nhiều phiên.

---

## 3. Điều khoản: cái gì được, cái gì không

**Được:** mỗi người đăng nhập Claude Code bằng **acc Pro của chính mình**, cùng làm một repo, mời nhau vào artifact/doc, xem link chia sẻ của nhau. Docs Claude Code nói rõ một người dùng cuối được "signing in to the unmodified Claude Code binary with their own Claude subscription" ([Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance.md)).

**Không được / không nên** (trích nguyên văn):

1. **Dùng chung 1 tài khoản.** Consumer Terms, mục 2 (hiệu lực 2025-10-08): *"You may not share your Account login information, Anthropic API key, or Account credentials with anyone else. You also may not make your Account available to anyone else."* ([Consumer Terms](https://www.anthropic.com/legal/consumer-terms))
2. **Công cụ gộp/xoay vòng nhiều acc để né hạn mức.** Usage Policy, mục "Do Not Abuse Our Platform" (hiệu lực 2026-11-12):
   - *"Coordinate malicious activity across multiple accounts, or create multiple accounts, to avoid detection, circumvent product guardrails, or generate identical or similar inputs that otherwise violate our Usage Policy"*
   - *"Intentionally bypass or interfere with capabilities, restrictions, or guardrails established within our products, including by circumvention of the account sign-up or log-in process … without prior authorization from Anthropic"*
   - *"Resell, proxy, or otherwise provide access to Claude through unauthorized means, including services that route requests through consumer subscriptions or misrepresent the product or client being used"*
   ([Usage Policy](https://www.anthropic.com/legal/aup))
3. **Định tuyến qua credential gói cá nhân bằng công cụ bên thứ ba.** Claude Code Legal: *"Anthropic does not permit third-party developers to offer Claude.ai login into their own applications, or to route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users. Moreover, developers may not collect, store, or intermediate Claude.ai credentials or session tokens"* và *"Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code and the Agent SDK."* ([Legal and compliance](https://code.claude.com/docs/en/legal-and-compliance.md))
4. **Truy cập tự động ngoài đường được phép.** Consumer Terms mục 3: *"Except when you are accessing our Services via an Anthropic API Key or where we otherwise explicitly permit it, to access the Services through automated or non-human means, whether through a bot, script, or otherwise."* ([Consumer Terms](https://www.anthropic.com/legal/consumer-terms)). Claude Code, `claude -p` và GitHub Action chính chủ là đường Anthropic cho phép.

Chế tài: *"we may warn you or throttle, limit, suspend, or terminate your access"* ([Usage Policy](https://www.anthropic.com/legal/aup)).

Áp vào STLab:
- Hai người làm hai việc khác nhau bằng hai acc là sử dụng bình thường.
- **Không** gom 2 acc vào một proxy (kiểu better-ccflare) để một người xài cả hai.
- **Không** để chị đăng nhập acc của Tuan trên máy chị, kể cả "tạm lúc hết hạn mức".
- **Không** dán `CLAUDE_CODE_OAUTH_TOKEN` của mình cho người kia dùng.
- Hết hạn mức thì đợi reset, bật usage credits hoặc lên Max.
- Delegate qua Codex/agy/Gemini (các dịch vụ khác) không thuộc phạm vi điều khoản Anthropic. Điều khoản của từng dịch vụ đó không xét ở đây.

---

## 4. Quy trình đề xuất cho 2 người trên 1 repo

### 4.1 Việc phải sửa trước: đưa "luật" vào chỗ chị nhận được

| Hiện trạng (kiểm 2026-12-02) | Hậu quả với máy chị | Đề xuất |
|---|---|---|
| ~70 mục quy tắc ở auto memory `C:\Users\hoang\.claude\projects\d--04-Stlab-04-STLAB-Toolhub\memory\` | Claude của chị **không biết**: khe +0,2 mm, PETG mặc định, .3mf nhiều plate, gờ âm dương, không vẽ support… | Rút các **quy tắc cứng** (không phải nhật ký dự án) vào `claude-workspace/CLAUDE.md` hoặc `.claude/rules/*.md` (commit). Memory chỉ giữ ghi chú cá nhân |
| 5 subagent (`check-runner`, `coder`, `doc-writer`, `git-scribe`, `voice-tuner`) ở `~/.claude/agents/` | Phiên của chị không có những agent này | Đưa bản gốc vào workspace (ví dụ `custom/agents/`, commit), rồi trên mỗi máy link vào `~/.claude/agents/` theo `links.tsv`. Làm vậy để giữ luật hiện có trong `claude-workspace/CLAUDE.md`: "`.claude/skills/`, `.claude/agents/` của dự án chỉ chứa symlink, không đưa lên git". Docs cho phép commit `.claude/agents/` thật, nhưng làm thế sẽ phá luật một nguồn của STLab. TODO Tuan chọn |
| Skills là symlink trong `~/.claude/skills/` trỏ vào `D:/04_Stlab/...` | Không có trên máy chị | Script setup máy (ví dụ `tools/setup-machine/`) tạo lại link theo đường dẫn repo trên máy đó, giữ nguyên quy tắc "một nguồn duy nhất" |
| `.claude/settings.json` có hook `python "D:/04_Stlab/04_STLAB_Toolhub/claude-workspace/custom/hooks/..."` | Hook lỗi nếu chị clone ở ổ hoặc đường dẫn khác | Đổi sang `${CLAUDE_PROJECT_DIR}/claude-workspace/custom/hooks/...` ([Hooks](https://code.claude.com/docs/en/hooks.md)), hoặc thống nhất cả 2 máy clone đúng `D:\04_Stlab\04_STLAB_Toolhub` |
| Quy tắc "tự commit + push" (memory) | 2 người cùng push `main` thì dễ conflict hoặc bị từ chối push | Thêm vào CLAUDE.md: `git pull --rebase` trước khi push; khu chung đi qua PR (4.3) |
| `CLAUDE.md` viết "Tuan" là người duyệt | Claude của chị hỏi chị nhưng lại tưởng là Tuan | Thêm mục "Người làm" và "người duyệt" theo dự án (4.2); `CLAUDE.local.md` mỗi máy ghi "mình là ai" |
| Công cụ ngoài: delegate.py, agy, Codex, Bambu Studio, SolidCraft | Máy chị phải cài và đăng nhập **bằng acc của chị** | Danh sách cài đặt trong README setup. Không chia sẻ token |

### 4.2 Chia việc: mỗi dự án một chủ

- Repo đã chia sẵn `maker/<du-an>/`, `stlab/…`, `tools/`. Ghi một bảng **chủ dự án** vào `claude-workspace/CLAUDE.md` (ví dụ chị: `english-curriculum`, tài liệu giáo dục; Tuan: firmware, CAD). Người không phải chủ thì không sửa thư mục đó khi chưa hỏi.
- **Khu chung** cần thống nhất trước khi sửa: `CLAUDE.md`, `.claude/`, `tools/`, `custom/skills/`, Toolhub web (`stlab/`?, TODO xác định đúng thư mục), `org/`.
- Bảng việc chung: **một file Markdown trong repo** (ví dụ `claude-workspace/org/board.md`: Đang làm / Chờ duyệt / Xong, mỗi dòng ghi người + dự án). Nếu muốn có kanban thì dùng Backlog.md. Không cần server.

### 4.3 Nhánh, commit, review

| Loại việc | Cách làm |
|---|---|
| Sửa trong thư mục dự án mình làm chủ | Commit thẳng `main` được, nhưng luôn `git pull --rebase` trước khi push |
| Việc dài hoặc thử nghiệm | Nhánh `<nguoi>/<du-an>-<viec>` (ví dụ `chi/english-curriculum-unit5`), hoặc `claude --worktree <ten>` ([Worktrees](https://code.claude.com/docs/en/worktrees.md)) |
| Sửa khu chung (CLAUDE.md, .claude/, tools/, skills, Toolhub) | **Bắt buộc PR**, người kia duyệt. Claude của người duyệt chạy `/code-review` trên PR bằng acc của người duyệt |
| Quy ước commit | Giữ kiểu repo hiện tại (`<du-an>: <mô tả>`); thêm dòng `Co-Authored-By` theo người. Memory "tự commit+push" chỉ áp cho thư mục mình làm chủ |
| File nhị phân lớn (.3mf, .blend, ảnh) | Không merge được, nên mỗi file chỉ một người sửa tại một thời điểm, ghi tên vào board |

Ai review ai: **Tuan review khu kỹ thuật** (firmware, CAD, tools); **chị review tài liệu giáo dục và nội dung**; khu chung thì người kia review. Đây là đề xuất, TODO để Tuan chốt.

### 4.4 Tránh xung đột CLAUDE.md và memory

- `CLAUDE.md` chung giữ **ngắn**, chỉ quy tắc dùng chung. Chi tiết dự án để ở `maker/<du-an>/CLAUDE.md` (Claude tự nạp khi đọc file trong thư mục đó, theo [Memory](https://code.claude.com/docs/en/memory.md)).
- Sở thích cá nhân để ở `CLAUDE.local.md` (đã gitignore) hoặc `~/.claude/CLAUDE.md` của từng người.
- Auto memory của mỗi người tự nằm trên máy người đó, **không bao giờ xung đột** vì không qua git. Cái giá là phải nhớ đưa quy tắc chung vào CLAUDE.md.
- Muốn bàn giao dự án giữa 2 người thì viết `HANDOFF.md` hoặc cập nhật README dự án trong commit (đúng quy tắc "README đủ + câu hỏi chờ" đang có). Không gửi memory cho nhau.

---

## 5. Kết luận và khuyến nghị

### Phương án chính: 2 acc Pro + git làm trung tâm

Mỗi người chạy Claude Code (VS Code) trên máy mình bằng acc Pro của mình. Repo GitHub chung chứa luật (CLAUDE.md, `.claude/rules`, agents, skills, settings dùng `${CLAUDE_PROJECT_DIR}`) và bảng việc Markdown. Mỗi dự án một chủ, khu chung đi PR, hai người review chéo. Artifact/Claude Docs mời bằng email chỉ dùng để xem ảnh duyệt, góp ý tài liệu.

| Phương án | Chi phí/tháng | Công thiết lập | Được | Mất |
|---|---|---|---|---|
| **A. 2 Pro + git (khuyến nghị)** | US$40 (2 × 20), hoặc US$34 nếu trả năm | 1 buổi: dọn mục 4.1 + thêm collaborator GitHub | Hợp lệ, hạn mức riêng mỗi người, luật chung theo git | Không chia sẻ Project claude.ai; quy tắc mới phải nhớ commit vào CLAUDE.md |
| B. A + GitHub Actions `@claude` | +phút Actions; token mỗi người | +1–2 giờ (workflow chọn token theo actor) | Gọi Claude review/sửa từ PR khi không ngồi máy | Runner không có SolidCraft/Bambu/ESP-IDF; dễ tiêu hạn mức ngầm |
| C. Lên Team (chỉ so sánh) | US$50 (2 × 25 theo tháng) | Chuyển acc vào org | Project chia sẻ, artifact editor trong org, admin | Đắt hơn US$10/tháng; không cần cho 2 người |
| ✗ Dùng chung 1 acc / proxy xoay acc | — | — | — | **Vi phạm điều khoản**, có thể bị khóa acc |

### Bước bắt đầu (theo thứ tự)

1. **GitHub**: Tuan thêm chị làm collaborator (quyền Write) cho repo `STLAB_Toolhub`. Chị clone về **đúng `D:\04_Stlab\04_STLAB_Toolhub`** nếu được (tránh lỗi đường dẫn tuyệt đối trong lúc chưa sửa hook).
2. **Máy chị**: cài Claude Code + VS Code extension, đăng nhập **acc Pro của chị** (`/login`), chạy `claude` một lần ở gốc repo để trust thư mục. Tạo `CLAUDE.local.md` ghi "Người dùng: chị của Tuan, phụ trách …".
3. **Dọn repo (một PR, Tuan duyệt)**:
   - rút quy tắc cứng từ memory vào `CLAUDE.md`/`.claude/rules/`;
   - đưa 5 subagent vào `custom/agents/` (bản gốc, commit);
   - đổi hook sang `${CLAUDE_PROJECT_DIR}`;
   - viết script setup máy tạo link skills và agents theo `links.tsv`;
   - thêm bảng chủ dự án + `org/board.md` + quy ước nhánh/PR.
4. **Thử một vòng**: chị làm một việc nhỏ trên nhánh `chi/...`, mở PR, Tuan chạy `/code-review` rồi merge. Kiểm tra Claude ở máy chị có tuân luật STLab không (đặt tên kebab-case, không sửa `community/`).
5. **(Tùy chọn)** Thử mời chị vào một artifact với "Can edit" để xác nhận tính năng beta trên Pro.
6. **(Sau, nếu cần)** Cài `@claude` Actions với 2 secret riêng.

### TODO

- TODO: xác nhận bằng thao tác thật rằng Pro mời email được "Can edit" cho artifact (support nói có, beta; docs Claude Code nói editor chỉ có ở Team/Enterprise).
- TODO: chưa có câu chữ chính thức về việc một workflow Actions dùng token Pro của A khi B gọi `@claude`. Đề xuất mỗi người một token cho chắc; muốn chắc tuyệt đối thì hỏi support.claude.com.
- TODO: Tuan chốt bảng chủ dự án và ai review khu nào.
- TODO: kiểm tra GitHub có cho bật branch protection trên repo private với gói GitHub hiện tại không (chưa tra docs GitHub).
- TODO: claude-squad trên Windows có cần WSL/tmux không (chưa thử); chỉ quan trọng nếu muốn dùng.
- TODO: tên GitHub và email Claude của chị (để mời collaborator và mời artifact).
