#!/bin/sh
# Installs the aiguillage skill for the coding agents found on this machine.
#
#   curl -fsSL https://raw.githubusercontent.com/Kimmyungetouh/aiguillage/main/install.sh | sh
#   curl -fsSL https://raw.githubusercontent.com/Kimmyungetouh/aiguillage/main/install.sh | sh -s -- claude
#
# Run it again to update. The files of the skill are replaced; your settings, in
# ~/.aiguillage, are never changed. A routing table you tuned in the folder of an
# older version is moved there, and the script says where.
set -eu

ARCHIVE="${AIGUILLAGE_ARCHIVE:-https://github.com/Kimmyungetouh/aiguillage/archive/refs/heads/main.tar.gz}"

usage() {
    cat <<'EOF'
Usage: install.sh [--lang en|fr] [claude] [codex] [gemini]

Installs the aiguillage skill for the tools named, or for every supported
tool found on this machine when none is named.

  claude    Claude Code            ~/.claude/skills/aiguillage
  codex     Codex                  ~/.codex/skills/aiguillage
  gemini    Antigravity            ~/.agents/skills/aiguillage

  --lang en|fr   still accepted, but there is a single version now: the agent
                 answers in your language
  -h, --help     show this help

Run it again to update. The files of the skill are replaced, so keep your
settings in ~/.aiguillage, which an update never changes.

Older versions kept the routing table in the folder of the skill (routing.md or
repartition.md). If you tuned it, an update moves it to ~/.aiguillage, as
claude-code.md, codex.md or antigravity.md, and it still applies. If you already
have that file, the table is kept next to it, as claude-code.old.md for example.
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

exists() {
    [ -e "$1" ] || [ -L "$1" ]
}

# Sets `dest`, the folder of the skill, and `settings`, the file of the user.
# The settings stay out of the folders of the tools, which protect their own.
place() {
    case "$1" in
        claude)
            dest="${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/aiguillage"
            settings="$user_folder/claude-code.md"
            ;;
        codex)
            dest="${CODEX_HOME:-$HOME/.codex}/skills/aiguillage"
            settings="$user_folder/codex.md"
            ;;
        gemini)
            dest="$HOME/.agents/skills/aiguillage"
            settings="$user_folder/antigravity.md"
            ;;
    esac
}

# True when the file is a table this project never shipped, so one the user
# tuned. The list holds the `cksum` of every table of the older versions.
tuned() {
    [ -f "$1" ] || return 1
    sum=$(cksum <"$1") || fail "cannot read $1"
    # Unquoted: some systems pad the numbers.
    set -- $sum
    case "$1 $2" in
        "994672052 3153" | "1878964051 3315" | "2898967255 1001" | "777091708 1018") return 1 ;;
        "1531993957 2107" | "605919522 2253" | "704663418 3345" | "1030985489 3497") return 1 ;;
        "2208957880 1119" | "903153060 1136" | "3562012992 2284" | "3264150273 2429") return 1 ;;
    esac
}

# Stops on what would make the install of a tool fail or write in the wrong
# place. Changes nothing: it runs for every tool before the first change.
check_one() {
    place "$1"
    for folder in "$dest" "$dest/agents" "$dest/routing"; do
        [ ! -L "$folder" ] || fail "$folder is a link: installing would change the folder it points to. Remove the link, then run this again"
        [ ! -e "$folder" ] || [ -d "$folder" ] || fail "$folder is not a folder"
    done
    for file in SKILL.md rules.md settings.md routing/claude-code.md routing/codex.md routing/antigravity.md agents/openai.yaml; do
        [ ! -d "$dest/$file" ] || fail "$dest/$file is a folder, where a file of the skill has to go"
    done
    for table in routing.md repartition.md; do
        if tuned "$dest/$table" && exists "$user_folder" && [ ! -d "$user_folder" ]; then
            fail "$user_folder is not a folder, and your $dest/$table has to move there"
        fi
    done
}

cleanup() {
    rm -rf "$tmp" "$new" "$moving"
}

# Sets `src` to a folder holding the skill: the checkout this script belongs
# to, or a fresh download of the repository.
locate() {
    if [ -f "$0" ] && [ "$(basename -- "$0")" = "install.sh" ]; then
        src=$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)
        [ ! -f "$src/skills/aiguillage/SKILL.md" ] || return 0
    fi

    found curl || fail "curl is needed to download the skill"
    found tar || fail "tar is needed to unpack the skill"
    tmp=$(mktemp -d)
    curl -fsSL "$ARCHIVE" -o "$tmp/aiguillage.tar.gz" || fail "the download failed: $ARCHIVE"
    tar -xzf "$tmp/aiguillage.tar.gz" -C "$tmp" || fail "the archive could not be unpacked"
    for src in "$tmp"/*/; do
        [ ! -f "$src/skills/aiguillage/SKILL.md" ] || return 0
    done
    fail "the archive does not contain the skill: $ARCHIVE"
}

# Takes a table of an older version out of the skill. $2 is the table in force.
retire() {
    table="$dest/$1"
    [ -f "$table" ] || return 0
    if tuned "$table"; then
        target="$settings"
        note="it still applies"
        if [ "$1" != "$2" ] || exists "$target"; then
            target="${settings%.md}.old.md"
            note="it is kept there but no longer read"
            n=1
            while exists "$target"; do
                n=$((n + 1))
                target="${settings%.md}.old-$n.md"
            done
        fi
        # The table gets its final name once whole, and the original goes last:
        # stopped at any point, one complete copy remains and no partial one is
        # read as settings.
        moving="$user_folder/.aiguillage-moving"
        rm -rf "$moving"
        mkdir -p "$moving"
        cp "$table" "$moving/table"
        [ "$(cksum <"$moving/table")" = "$(cksum <"$table")" ] || fail "could not copy $table"
        mv "$moving/table" "$target"
        rm -rf "$moving"
        printf '        your %s moved to %s: %s\n' "$1" "$target" "$note"
    fi
    rm -f "$table"
}

install_one() {
    place "$1"
    printf '%-7s %s\n' "$1" "$dest"

    # A whole copy first: a full disk or a folder that cannot be written stops
    # here, with the installed version still complete.
    new="$dest/.aiguillage-new"
    rm -rf "$new"
    mkdir -p "$dest"
    cp -R "$src/skills/aiguillage" "$new"

    in_force="routing.md"
    if grep -q 'repartition\.md' "$dest/SKILL.md" 2>/dev/null &&
        ! grep -q 'routing\.md' "$dest/SKILL.md"; then
        in_force="repartition.md"
    fi
    retire routing.md "$in_force"
    retire repartition.md "$in_force"

    # File by file, because the folder may hold files of the user.
    files=$(CDPATH='' cd -- "$new" && find . -type f)
    printf '%s\n' "$files" | while IFS= read -r file; do
        mkdir -p "$dest/${file%/*}"
        mv -f "$new/$file" "$dest/$file"
    done
    rm -rf "$new"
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

    user_folder="$HOME/.aiguillage"
    for tool in $tools; do
        check_one "$tool"
    done

    tmp="" new="" moving=""
    trap cleanup EXIT
    trap 'exit 1' HUP INT TERM
    locate

    if [ "$lang" = "fr" ]; then
        echo "There is a single version now: the agent answers in the language you write in."
    fi
    for tool in $tools; do
        install_one "$tool"
    done
    echo "Done. Start a new session, then call the skill: /aiguillage (\$aiguillage in Codex)."
}

# Everything runs from here, so a download cut short runs nothing.
main "$@"
