#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

# Print the latest v* tag, or v0.0.0 when there is none.
last_tag() {
    git describe --tags --abbrev=0 --match 'v*' 2>/dev/null || echo "v0.0.0"
}

# Print the strongest bump (major, minor, patch, none) of the commits since a tag.
bump_type() {
    local tag="$1" range="HEAD" bump="none" subject subjects
    if git rev-parse -q --verify "refs/tags/$tag" >/dev/null; then
        range="$tag..HEAD"
    fi
    subjects="$(git log "$range" --format=%s)"
    while IFS= read -r subject; do
        if [[ "$subject" =~ ^feat(\([^\)]*\))?! || "$subject" == *"BREAKING CHANGE"* ]]; then
            bump="major"
            break
        elif [[ "$subject" =~ ^feat(\([^\)]*\))?: ]]; then
            bump="minor"
        elif [[ "$subject" =~ ^fix(\([^\)]*\))?: && "$bump" == "none" ]]; then
            bump="patch"
        fi
    done <<< "$subjects"
    echo "$bump"
}

# Print the version that follows a tag for a bump type, or nothing for "none".
next_version() {
    local major minor patch
    IFS=. read -r major minor patch <<< "${1#v}"
    case "$2" in
        major) echo "v$((major + 1)).0.0" ;;
        minor) echo "v$major.$((minor + 1)).0" ;;
        patch) echo "v$major.$minor.$((patch + 1))" ;;
        *) echo "" ;;
    esac
}

main() {
    local tag bump next
    tag="$(last_tag)"
    bump="$(bump_type "$tag")"
    next="$(next_version "$tag" "$bump")"
    echo "Last tag: $tag, bump: $bump, next: ${next:-none}"
    if [[ -n "${GITHUB_OUTPUT:-}" ]]; then
        echo "next=$next" >> "$GITHUB_OUTPUT"
    fi
}

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
    main
fi
