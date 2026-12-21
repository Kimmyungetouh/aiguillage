#!/bin/sh
# Installs the aiguillage skill for the coding agents found on this machine.
#
#   curl -fsSL https://raw.githubusercontent.com/Kimmyungetouh/aiguillage/main/install.sh | sh
#   curl -fsSL https://raw.githubusercontent.com/Kimmyungetouh/aiguillage/main/install.sh | sh -s -- --lang fr claude
#
# Run it again to update: the routing table you tuned is kept.
set -eu

ARCHIVE="${AIGUILLAGE_ARCHIVE:-https://github.com/Kimmyungetouh/aiguillage/archive/refs/heads/main.tar.gz}"

usage() {
    cat <<'EOF'
Usage: install.sh [--lang en|fr] [claude] [codex] [gemini]

Installs the aiguillage skill for the tools named, or for every supported
tool found on this machine when none is named.

  claude    Claude Code            ~/.claude/skills/aiguillage
  codex     Codex                  ~/.codex/skills/aiguillage
  gemini    Gemini, Antigravity    ~/.agents/skills/aiguillage

  --lang en|fr   language of the skill (default: en, or $AIGUILLAGE_LANG)
  -h, --help     show this help

An existing routing table is kept, so running the script again updates the
instructions without losing your settings.
EOF
}

fail() {
    printf 'install.sh: %s\n' "$1" >&2
    exit 1
}

found() {
    command -v "$1" >/dev/null 2>&1
}

# Prints the tools this machine has, one per word.
detect() {
    if found claude || [ -d "${CLAUDE_CONFIG_DIR:-$HOME/.claude}" ]; then
        printf 'claude '
    fi
    if found codex || [ -d "${CODEX_HOME:-$HOME/.codex}" ]; then
        printf 'codex '
    fi
    if found agy || found gemini || [ -d "$HOME/.gemini" ]; then
        printf 'gemini '
    fi
}

# Sets `src` to a folder holding the skills: the checkout this script belongs
# to, or a fresh download of the repository.
locate() {
    if [ -f "$0" ] && [ "$(basename -- "$0")" = "install.sh" ]; then
        here=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
        if [ -f "$here/claude/SKILL.md" ] && [ -f "$here/fr/claude/SKILL.md" ]; then
            src="$here"
            return
        fi
    fi

    found curl || fail "curl is needed to download the skill"
    found tar || fail "tar is needed to unpack the skill"
    tmp=$(mktemp -d)
    trap 'rm -rf "$tmp"' EXIT
    trap 'exit 1' INT TERM
    curl -fsSL "$ARCHIVE" -o "$tmp/aiguillage.tar.gz" || fail "the download failed: $ARCHIVE"
    tar -xzf "$tmp/aiguillage.tar.gz" -C "$tmp" || fail "the archive could not be unpacked"
    src=$(find "$tmp" -mindepth 1 -maxdepth 1 -type d | head -n 1)
    if [ -z "$src" ] || [ ! -f "$src/claude/SKILL.md" ]; then
        fail "the archive does not contain the skill: $ARCHIVE"
    fi
}

install_one() {
    tool="$1"
    case "$tool" in
        claude) dest="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/aiguillage" ;;
        codex) dest="${CODEX_HOME:-$HOME/.codex}/skills/aiguillage" ;;
        gemini) dest="$HOME/.agents/skills/aiguillage" ;;
    esac
    if [ "$lang" = "fr" ]; then
        from="$src/fr/$tool"
        table="repartition.md"
        other="routing.md"
    else
        from="$src/$tool"
        table="routing.md"
        other="repartition.md"
    fi
    [ -f "$from/SKILL.md" ] || fail "missing in the source: $from/SKILL.md"

    mkdir -p "$dest"
    cp "$from/SKILL.md" "$dest/SKILL.md"
    if [ -d "$from/agents" ]; then
        mkdir -p "$dest/agents"
        cp "$from/agents/"* "$dest/agents/"
    fi
    if [ -f "$dest/$table" ]; then
        kept=", your $table is kept"
    else
        cp "$from/$table" "$dest/$table"
        kept=""
    fi

    printf '%-7s %s (%s%s)\n' "$tool" "$dest" "$lang" "$kept"
    if [ -f "$dest/$other" ]; then
        printf '        %s is the table of the other language: this version does not read it\n' "$other"
    fi
}

main() {
    lang="${AIGUILLAGE_LANG:-en}"
    tools=""
    while [ $# -gt 0 ]; do
        case "$1" in
            --lang)
                [ $# -ge 2 ] || fail "--lang needs a value: en or fr"
                lang="$2"
                shift 2
                ;;
            --lang=*)
                lang="${1#--lang=}"
                shift
                ;;
            -h | --help)
                usage
                exit 0
                ;;
            claude | codex | gemini)
                tools="$tools $1"
                shift
                ;;
            *)
                fail "unknown argument: $1 (see --help)"
                ;;
        esac
    done
    case "$lang" in
        en | fr) ;;
        *) fail "unknown language: $lang (en or fr)" ;;
    esac

    if [ -z "$tools" ]; then
        tools=$(detect)
        [ -n "$tools" ] || fail "no supported tool was found; name one: claude, codex or gemini"
    fi

    locate
    for tool in $tools; do
        install_one "$tool"
    done
    echo "Done. Start a new session, then call the skill: /aiguillage (\$aiguillage in Codex)."
}

# Everything runs from here, so a download cut short runs nothing.
main "$@"
