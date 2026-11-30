#!/bin/sh
# Day 5 - Bungkus semua Skill + script menjadi satu plugin Claude Code yang bisa dibagikan ke tim.
# Pakai: sh scripts/package_plugin.sh   -> folder dist/sdlc-waterfall-plugin/
set -e
OUT=dist/sdlc-waterfall-plugin
rm -rf "$OUT"; mkdir -p "$OUT/.claude-plugin" "$OUT/skills" "$OUT/scripts"
cp -R .claude/skills/* "$OUT/skills/"
cp scripts/*.py "$OUT/scripts/"
cp CLAUDE.md "$OUT/CLAUDE.template.md"
cat > "$OUT/.claude-plugin/plugin.json" <<'JSON'
{
  "name": "sdlc-waterfall",
  "version": "0.1.0",
  "description": "Skill fase Waterfall (UR, Screen Image, rencana PU, test pack, traceability) untuk latihan. Draf, data fiktif.",
  "author": { "name": "Mentor training (draf)" }
}
JSON
echo "Plugin dibuat di $OUT"
find "$OUT" -maxdepth 2 | sort
