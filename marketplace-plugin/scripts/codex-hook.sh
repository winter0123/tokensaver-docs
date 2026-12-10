#!/bin/sh
set -eu
root=${PLUGIN_ROOT:?PLUGIN_ROOT is required}
base=${TOKENSAVER_DOCS_RUNTIME_HOME:-"$HOME/Library/Application Support/tokensaver-docs/marketplace-runtime"}
case "$(uname -m)" in arm64|aarch64) cpu=arm64;; *) cpu=x64;; esac
binary="$base/v0.5.15/darwin-$cpu/bin/tokensaver-docs"
input=$(mktemp)
trap 'rm -f "$input"' EXIT HUP INT TERM
cat > "$input"
if grep -Eiq '"hook_event_name"[[:space:]]*:[[:space:]]*"UserPromptSubmit"' "$input"; then
  grep -Eiq '(\.(md|markdown|pdf|docx?|xlsx?|html?|txt)(["[:space:]]|$)|document|attachment|policy|contract|report|refund|invoice|receipt|summari[sz]|compare|research|exception|deadline|shipping|vat|tax|then|what about|문서|첨부|정책|계약|보고서|환불|반품|영수증|요약|비교|조사|정리|예외|기한|배송|부가세|세금|그럼|그러면|그건|이건)' "$input" || { printf '{}\n'; exit 0; }
elif grep -Eiq '"hook_event_name"[[:space:]]*:[[:space:]]*"PreToolUse"' "$input"; then
  if [ ! -x "$binary" ] \
    || ! grep -Eiq '"tool_name"[[:space:]]*:[[:space:]]*"Bash"' "$input" \
    || ! grep -Eiq '(cat|nl|sed|head|tail|less|more|rg|grep|awk|wc|python|perl|ruby|node|context|tokensaver-docs)' "$input" \
    || ! grep -Eiq '(\.(md|markdown|pdf|docx?|xlsx?|html?|txt)(["[:space:]]|$)|docs/tokensaver-docs/(converted|raw))' "$input"; then
    printf '{}\n'
    exit 0
  fi
else
  printf '{}\n'
  exit 0
fi
if [ ! -x "$binary" ] && ! grep -Eiq '"hook_event_name"[[:space:]]*:[[:space:]]*"UserPromptSubmit"' "$input"; then
  printf '{}\n'
  exit 0
fi
sh "$root/scripts/run.sh" knowledge hook < "$input"
