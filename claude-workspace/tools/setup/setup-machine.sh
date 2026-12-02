#!/usr/bin/env bash
# Cai may moi de lam chung repo STLab (Tuan + chi, 2026-12-02). Chay trong Git Bash tu goc repo:
#   bash claude-workspace/tools/setup/setup-machine.sh          # kiem + clone community + tao symlink
#   bash claude-workspace/tools/setup/setup-machine.sh --check  # chi kiem, khong doi gi
# Can: Git for Windows, Python 3, Claude Code (dang nhap tai khoan Claude Pro cua CHINH MINH).
# Symlink tren Windows can bat Developer Mode (Settings > System > For developers) hoac chay Git Bash bang quyen admin.
set -u
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
WS="$ROOT/claude-workspace"
CHECK_ONLY=0; [ "${1:-}" = "--check" ] && CHECK_ONLY=1
fail=0
ok()   { echo "OK    $*"; }
bad()  { echo "THIEU $*"; fail=1; }

command -v git >/dev/null && ok "git $(git --version | cut -d' ' -f3)" || bad "git"
if command -v python >/dev/null; then ok "python $(python --version 2>&1 | cut -d' ' -f2)"; else bad "python (can cho hook)"; fi
python -c "import yaml" 2>/dev/null && ok "pyyaml" || bad "pyyaml: python -m pip install pyyaml"
command -v claude >/dev/null && ok "claude code (CLI)" \
  || echo "LUU Y claude CLI khong co tren PATH – dung extension Claude Code trong VS Code cung duoc"
[ -n "$(git -C "$ROOT" config user.name)" ] && ok "git user.name = $(git -C "$ROOT" config user.name)" \
  || bad "git config user.name / user.email (ten cua chinh minh)"
[ -f "$ROOT/.claude/settings.json" ] && ok ".claude/settings.json (hook dung \$CLAUDE_PROJECT_DIR)" || bad ".claude/settings.json"
[ -f "$ROOT/.claude/rules/stlab-shared-rules.md" ] && ok "quy tac chung .claude/rules" || bad ".claude/rules/stlab-shared-rules.md"

if [ "$CHECK_ONLY" = 0 ]; then
  echo "--- clone repo cong dong theo community/pins.tsv (lau lan dau)"
  bash "$WS/community/update-community.sh" clone
  echo "--- tao symlink skill/agent theo community/links.tsv"
  bash "$WS/community/update-community.sh" link
fi
echo "--- kiem symlink"
bash "$WS/community/update-community.sh" verify | grep -v "^ok" | head -40

[ "$fail" = 0 ] && echo "XONG. Mo VS Code tai $ROOT, chay 'claude', go /agents de thay agent STLab." \
  || { echo "CON THIEU (xem dong THIEU o tren)."; exit 1; }
