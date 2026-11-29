#!/usr/bin/env bash
# 一键把本仓库推到 GitHub 并开 Pages。
#   ./push.sh                 用仓库名 caishu-weekly
#   ./push.sh <afdian-id>     同时把落地页的订阅链接换成 https://ifdian.net/a/<id>
set -euo pipefail
cd "$(dirname "$0")"
REPO="${REPO:-caishu-weekly}"

if [ $# -ge 1 ] && [ -n "$1" ]; then
  sed -i '' "s|https://ifdian.net/a/YOUR_ID|https://ifdian.net/a/$1|" index.html
  echo "[+] 订阅链接已设为 https://ifdian.net/a/$1"
fi

git init -b main >/dev/null 2>&1 || true
git add -A
git -c user.name="Hiuchi020" -c user.email="hiuchi020@users.noreply.github.com" \
    commit -m "彩数周报：落地页 + 7 彩种数据 + 复算脚本 + Pages" >/dev/null || echo "[=] 没有新改动"
gh repo create "$REPO" --public --source . --remote origin --push --description "彩数周报：把 7 个彩种的公开开奖数据排成一册周报（数据 + 复算脚本 + 落地页）"
gh api -X POST "repos/{owner}/$REPO/pages" -f build_type=workflow >/dev/null 2>&1 || true
echo "[+] https://github.com/$(gh api user -q .login)/$REPO"
echo "[+] Pages: https://$(gh api user -q .login).github.io/$REPO/"
