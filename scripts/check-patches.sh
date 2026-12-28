#!/usr/bin/env bash
# Apply patches/ to the upstream commit pinned in the Dockerfile and say which
# one stopped fitting. The image build does the same, but buries the reason.
set -euo pipefail

root=$(cd "$(dirname "$0")/.." && pwd)
repo=$(sed -n 's/^ARG UPSTREAM_REPO=//p' "$root/Dockerfile")
sha=$(sed -n 's/^ARG UPSTREAM_SHA=//p' "$root/Dockerfile")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

git clone --quiet --filter=blob:none "$repo" "$work/upstream"
git -C "$work/upstream" checkout --quiet "$sha"

failed=()
for patch in "$root"/patches/*.patch; do
  name=patches/${patch##*/}
  if git -C "$work/upstream" apply "$patch"; then
    echo "ok: $name"
  else
    echo "::error file=$name,title=Scraper patch no longer applies::$name does not apply to upstream ${sha}. Rework the patch before merging this pin (README, 'Upgrading the scraper')."
    failed+=("$name")
  fi
done

if ((${#failed[@]})); then
  {
    echo "### Scraper patch no longer applies"
    echo
    echo "Upstream \`$sha\` changed code these patches touch. This is the guard working: rework them before merging the pin."
    echo
    printf -- '- `%s`\n' "${failed[@]}"
  } >>"${GITHUB_STEP_SUMMARY:-/dev/stderr}"
  exit 1
fi
