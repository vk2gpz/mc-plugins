#!/bin/bash
# Connect a plugin repository to mc-plugins:
#   1. sets its MC_PLUGINS_TOKEN secret from the macOS Keychain item "mc-plugins-token"
#   2. adds .github/workflows/release-to-mc-plugins.yml (commit + push to its default branch)
#   3. with --publish-latest: publishes its latest existing release now
#
# usage: tools/connect-plugin.sh <PluginRepo> [--publish-latest]
# one-time setup: security add-generic-password -a "$USER" -s mc-plugins-token -w
set -euo pipefail
OWNER=vk2gpz
repo=${1:?usage: connect-plugin.sh <PluginRepo> [--publish-latest]}
here=$(cd "$(dirname "$0")" && pwd)

token=$(security find-generic-password -s mc-plugins-token -w 2>/dev/null) ||
  { echo "Keychain item 'mc-plugins-token' not found" >&2; exit 1; }
printf %s "$token" | gh secret set MC_PLUGINS_TOKEN -R "$OWNER/$repo"
unset token
echo "Secret MC_PLUGINS_TOKEN set on $OWNER/$repo"

branch=$(gh repo view "$OWNER/$repo" --json defaultBranchRef --jq .defaultBranchRef.name)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
git clone -q --depth 1 --branch "$branch" "git@github.com:$OWNER/$repo.git" "$tmp/r"
mkdir -p "$tmp/r/.github/workflows"
cp "$here/release-to-mc-plugins.yml" "$tmp/r/.github/workflows/release-to-mc-plugins.yml"
if [ -n "$(git -C "$tmp/r" status --porcelain)" ]; then
  git -C "$tmp/r" add .github/workflows/release-to-mc-plugins.yml
  git -C "$tmp/r" -c user.name=vk2gpz -c user.email=vk2gpz@users.noreply.github.com \
    commit -qm "Publish releases to mc-plugins"
  git -C "$tmp/r" push -q origin "$branch"
  echo "Workflow added to $OWNER/$repo ($branch)"
else
  echo "Workflow already up to date in $OWNER/$repo"
fi

if [ "${2:-}" = "--publish-latest" ]; then
  tag=$(gh release view -R "$OWNER/$repo" --json tagName --jq .tagName)
  sleep 3
  gh workflow run release-to-mc-plugins.yml -R "$OWNER/$repo" -f tag="$tag"
  echo "Publishing $tag: gh run list -R $OWNER/$repo -w release-to-mc-plugins.yml"
fi
