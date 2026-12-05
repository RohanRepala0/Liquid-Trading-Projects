#!/usr/bin/env bash
# Starts the sports-leader MCP server (github.com/WalrusQuant/sports-leader-mcp, MIT) over stdio.
# Pinned to the commit that was reviewed; the first start clones and builds it (about a minute).
# stdout belongs to the MCP protocol, so every build message goes to stderr.
set -euo pipefail
SHA=2b7b9b3ed63f2c606264892483577b23e595628e
DIR="${SPORTS_LEADER_MCP_DIR:-$HOME/.cache/sports-leader-mcp/$SHA}"
if [ ! -f "$DIR/dist/index.js" ]; then
  {
    rm -rf "$DIR.tmp" && mkdir -p "$DIR.tmp"
    git -C "$DIR.tmp" init -q
    git -C "$DIR.tmp" fetch -q --depth 1 https://github.com/WalrusQuant/sports-leader-mcp "$SHA"
    git -C "$DIR.tmp" checkout -q FETCH_HEAD
    (cd "$DIR.tmp" && npm ci --no-audit --no-fund && npm run build)
    rm -rf "$DIR" && mv "$DIR.tmp" "$DIR"
  } 1>&2
fi
# Node's built-in fetch ignores HTTPS_PROXY unless told to use it (Node >= 22.21).
export NODE_USE_ENV_PROXY=1
exec node "$DIR/dist/index.js"
