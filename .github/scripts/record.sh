#!/usr/bin/env bash
# Commit published ids and performance files to main (after every publish round and at the end of a run).
files=$(ls posts.json docs/daily/performance.json docs/daily/performance.md docs/daily/followers.csv docs/daily/music-performance.json 2>/dev/null)
if [ -n "$(git status --porcelain -- $files)" ]; then
  git config user.name "github-actions[bot]"
  git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
  git add -- $files
  git commit -m "Record published posts [skip ci]"
  # the daily content run pushes to main too: rebase on it rather than fail
  python publish.py --export-records /tmp/records.json
  ok=0
  for i in 1 2 3; do
    if git pull --rebase -q; then git push && ok=1 && break; fi
    # conflict: start again from the newest main and re-apply this run's records (ids are never dropped)
    git rebase --abort 2>/dev/null || true
    git fetch -q origin main && git reset -q --hard origin/main
    python publish.py --apply-records /tmp/records.json
    git add -- $files && git commit -qm "Record published posts [skip ci]" || true
    git push && ok=1 && break
    sleep 5
  done
  if [ "$ok" != 1 ]; then echo "::error::published ids could NOT be recorded on main"; exit 1; fi
else
  echo "No manifest changes."
fi
