#!/bin/sh
# Tests of install.sh for the one-folder layout.
#
#   sh scripts/test_install.sh
#
# TEST_SHELL=dash runs the installer under another shell.
# AIGUILLAGE_TEST_INSTALL=/path/to/script tests another copy of the installer.
set -u

unset CLAUDE_CONFIG_DIR CODEX_HOME AIGUILLAGE_LANG AIGUILLAGE_ARCHIVE CDPATH

ROOT=$(cd -- "$(dirname -- "$0")/.." && pwd) || exit 1
INSTALL="${AIGUILLAGE_TEST_INSTALL:-$ROOT/install.sh}"
TEST_SHELL="${TEST_SHELL:-sh}"
# The last commits of the old layout, both languages.
OLD_COMMITS="bd1c355 1982ea5"
TOOLS="claude codex gemini"

stop() {
    printf 'test_install.sh: %s\n' "$1" >&2
    exit 1
}

[ -f "$INSTALL" ] || stop "no installer at $INSTALL"
[ -f "$ROOT/skills/aiguillage/SKILL.md" ] || stop "no skill in $ROOT/skills/aiguillage"

tmp_root=${TMPDIR:-/tmp}
BASE=$(mktemp -d "${tmp_root%/}/aiguillage-test.XXXXXX") || stop "mktemp failed"
trap 'rm -rf "$BASE"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM HUP

# ---------------------------------------------------------------- fixtures

# The old files come from the history. A shallow clone lacks them, and a
# skipped update test would look like a passing one.
fetch_old() {
    mkdir -p "$(dirname -- "$BASE/old/$1/$2")"
    git -C "$ROOT" show "$1:$2" >"$BASE/old/$1/$2" 2>/dev/null ||
        stop "git cannot read $1:$2. These tests need the full history: make a full clone (git fetch --unshallow)."
}

for commit in $OLD_COMMITS; do
    for tool in $TOOLS; do
        fetch_old "$commit" "$tool/SKILL.md"
        fetch_old "$commit" "$tool/routing.md"
        fetch_old "$commit" "fr/$tool/SKILL.md"
        fetch_old "$commit" "fr/$tool/repartition.md"
    done
    fetch_old "$commit" codex/agents/openai.yaml
    fetch_old "$commit" fr/codex/agents/openai.yaml
done

# A pristine copy to compare with, so that an installer which damages its
# source cannot make a comparison pass.
REF="$BASE/ref"
cp -R "$ROOT/skills/aiguillage" "$REF" || stop "cannot copy the skill"
find "$REF" -name .DS_Store -exec rm -f {} +

# A PATH with the system commands but none of the coding agents, so that
# detection sees only what a case puts in its HOME.
BIN="$BASE/bin"
mkdir "$BIN"
ln -s /usr/bin/* "$BIN/" 2>/dev/null
ln -s /bin/* "$BIN/" 2>/dev/null
for command in sh git tar curl diff cksum mktemp "$TEST_SHELL"; do
    case "$command" in */*) continue ;; esac
    [ -e "$BIN/$command" ] && continue
    real=$(command -v "$command") || stop "$command is needed"
    ln -s "$real" "$BIN/$command"
done
rm -f "$BIN/claude" "$BIN/codex" "$BIN/gemini" "$BIN/agy"

# Archives shaped like the ones GitHub serves: a single top folder.
# COPYFILE_DISABLE keeps the tar of macOS from adding ._ files.
pack() {
    COPYFILE_DISABLE=1 tar -czf "$BASE/$1.tar.gz" -C "$BASE/pack/$1" aiguillage-main ||
        stop "cannot build the archive $1"
}
mkdir -p "$BASE/pack/good/aiguillage-main" "$BASE/pack/noskill/aiguillage-main/skills/aiguillage"
cp "$INSTALL" "$BASE/pack/good/aiguillage-main/install.sh"
mkdir "$BASE/pack/good/aiguillage-main/skills"
cp -R "$REF" "$BASE/pack/good/aiguillage-main/skills/aiguillage"
pack good
echo "readme" >"$BASE/pack/noskill/aiguillage-main/README.md"
cp "$REF/settings.md" "$BASE/pack/noskill/aiguillage-main/skills/aiguillage/settings.md" 2>/dev/null
pack noskill
echo "<html>not found</html>" >"$BASE/garbage.tar.gz"

# ---------------------------------------------------------------- helpers
# A case runs in a subshell, and the first unmet expectation ends it.

die() {
    printf '%s' "$1" >"$CASE/why"
    exit 1
}

# What the installer printed, on one line, for a failure message.
said() {
    tr '\n' ' ' <"$CASE/out" | cut -c1-300
}

# Runs the installer from a throwaway checkout. The archive points nowhere:
# a checkout install must not download, and no test may reach the network.
# XLANG, XCC and XCH stand for the variables a user can set.
run() {
    (cd "$CASE" && env -i HOME="$H" PATH="$BIN" TMPDIR="$CASE/tmp" \
        AIGUILLAGE_ARCHIVE="file://$BASE/a-checkout-must-not-download" \
        ${XLANG:+"AIGUILLAGE_LANG=$XLANG"} \
        ${XCC:+"CLAUDE_CONFIG_DIR=$XCC"} \
        ${XCH:+"CODEX_HOME=$XCH"} \
        "$TEST_SHELL" "$CASE/src/install.sh" "$@") </dev/null >"$CASE/out" 2>&1
    STATUS=$?
}

# The installer read from a pipe, as with curl | sh. $1 is the archive.
pipe() {
    archive=$1
    shift
    (cd "$CASE" && env -i HOME="$H" PATH="$BIN" TMPDIR="$CASE/tmp" \
        AIGUILLAGE_ARCHIVE="file://$archive" \
        "$TEST_SHELL" -s -- "$@") <"$CASE/src/install.sh" >"$CASE/out" 2>&1
    STATUS=$?
}

dest_of() {
    case "$1" in
        claude) echo "${XCC:-$H/.claude}/skills/aiguillage" ;;
        codex) echo "${XCH:-$H/.codex}/skills/aiguillage" ;;
        gemini) echo "$H/.agents/skills/aiguillage" ;;
    esac
}

# The user's files are in one neutral folder, because the tools protect their
# own from writes. CLAUDE_CONFIG_DIR and CODEX_HOME never move it.
name_of() {
    case "$1" in
        claude) echo claude-code ;;
        codex) echo codex ;;
        gemini) echo antigravity ;;
    esac
}

settings_of() {
    echo "$H/.aiguillage/$(name_of "$1").md"
}

# old_of TOOL [N]: where a table that cannot become the settings is kept.
old_of() {
    echo "$H/.aiguillage/$(name_of "$1").old${2:+-$2}.md"
}

table_of() {
    case "$1" in
        en) echo routing.md ;;
        fr) echo repartition.md ;;
    esac
}

# old_install TOOL COMMIT LANG: the folder as the old installer left it.
old_install() {
    from="$BASE/old/$2"
    [ "$3" = fr ] && from="$from/fr"
    into=$(dest_of "$1")
    mkdir -p "$into" || die "setup: cannot create $into"
    cp "$from/$1/SKILL.md" "$from/$1/$(table_of "$3")" "$into/" || die "setup: cannot copy the old files"
    if [ "$1" = codex ]; then
        mkdir -p "$into/agents"
        cp "$from/$1/agents/openai.yaml" "$into/agents/"
    fi
}

# Adds a tuned table to an old install and keeps a copy to compare with.
# The missing final newline and the CR catch a move that rewrites lines.
tune() {
    printf 'tuned by me: %s\r\nlast line without newline' "$2" >>"$1"
    cp "$1" "$CASE/$2"
}

# Everything under a folder: names, kinds and contents.
snapshot() {
    (cd "$1" && find . -type d | LC_ALL=C sort &&
        find . -type l | LC_ALL=C sort &&
        find . -type f -exec cksum {} + | LC_ALL=C sort)
}

succeeded() {
    [ "$STATUS" -eq 0 ] || die "expected exit 0, found $STATUS: $(said)"
}

refused() {
    [ "$STATUS" -ne 0 ] || die "expected a non-zero exit, found 0: $(said)"
}

says() {
    grep -qF -- "$1" "$CASE/out" || die "expected the output to hold '$1', found: $(said)"
}

exact() {
    [ -d "$1" ] || die "expected the folder $1, found none: $(said)"
    delta=$(diff -r "$REF" "$1" 2>&1) ||
        die "expected an exact copy of skills/aiguillage in $1, found: $(printf '%s' "$delta" | head -n 4 | tr '\n' ' ')"
}

same_file() {
    [ -f "$2" ] || die "expected the file $2, found none: $(said)"
    diff "$1" "$2" >/dev/null 2>&1 ||
        die "expected $2 with cksum $(cksum <"$1"), found $(cksum <"$2")"
}

absent() {
    if [ -e "$1" ] || [ -L "$1" ]; then
        die "expected no $1, found one"
    fi
}

# The folder of the user's files is made only when a table moves there.
no_user_folder() {
    absent "$H/.aiguillage"
}

unchanged() {
    now=$(snapshot "$1")
    [ "$now" = "$2" ] || die "expected $1 unchanged, found it changed: $(said)"
}

# run_case NAME FUNCTION [ARGS]: fresh HOME, one line of result, clean up.
PASSED=0
FAILED=0
run_case() {
    name=$1
    shift
    CASE="$BASE/case"
    H="$CASE/my home"
    XLANG="" XCC="" XCH=""
    mkdir -p "$H" "$CASE/tmp" "$CASE/src/skills" || stop "cannot create a case folder"
    cp "$INSTALL" "$CASE/src/install.sh"
    cp -R "$REF" "$CASE/src/skills/aiguillage"
    : >"$CASE/out"
    if ("$@"); then
        PASSED=$((PASSED + 1))
        printf 'ok      %s\n' "$name"
    else
        FAILED=$((FAILED + 1))
        printf 'FAILED  %s: %s\n' "$name" "$(cat "$CASE/why" 2>/dev/null || echo 'the case stopped without a message')"
    fi
    rm -rf "$CASE"
}

# ---------------------------------------------------------------- cases

fresh_install() {
    run claude codex gemini
    succeeded
    for tool in $TOOLS; do
        exact "$(dest_of "$tool")"
        grep "^$tool " "$CASE/out" | grep -qF -- "$(dest_of "$tool")" ||
            die "expected a line starting with '$tool' that gives $(dest_of "$tool"), found: $(said)"
    done
    no_user_folder
    last=$(tail -n 1 "$CASE/out")
    case "$last" in
        *"new session"*/aiguillage*) ;;
        *) die "expected a last line about a new session and /aiguillage, found: $last" ;;
    esac
}

only_found_tools() {
    mkdir "$H/.codex"
    run
    succeeded
    exact "$(dest_of codex)"
    absent "$H/.claude"
    absent "$H/.agents"
}

untuned_update() { # tool commit lang
    old_install "$1" "$2" "$3"
    run "$1"
    succeeded
    absent "$(dest_of "$1")/$(table_of "$3")"
    no_user_folder
    exact "$(dest_of "$1")"
}

tuned_moves() { # lang
    for tool in $TOOLS; do
        old_install "$tool" 1982ea5 "$1"
        table="$(dest_of "$tool")/$(table_of "$1")"
        # Codex gets an edit that keeps the size: size alone does not tell.
        if [ "$tool" = codex ]; then
            sed 's/e/E/' "$table" >"$CASE/$tool" && cp "$CASE/$tool" "$table"
        else
            tune "$table" "$tool"
        fi
    done
    run claude codex gemini
    succeeded
    for tool in $TOOLS; do
        settings=$(settings_of "$tool")
        same_file "$CASE/$tool" "$settings"
        says "$settings"
        absent "$(dest_of "$tool")/$(table_of "$1")"
        absent "$(old_of "$tool")"
        exact "$(dest_of "$tool")"
    done
}

settings_already_there() { # tool, number of names already taken
    old_install "$1" 1982ea5 en
    tune "$(dest_of "$1")/routing.md" tuned
    mkdir "$H/.aiguillage"
    echo "my settings" >"$(settings_of "$1")"
    cp "$(settings_of "$1")" "$CASE/settings"
    expected=$(old_of "$1")
    if [ "$2" -ge 1 ]; then
        echo "first kept table" >"$(old_of "$1")"
        cp "$(old_of "$1")" "$CASE/first"
        expected=$(old_of "$1" 2)
    fi
    if [ "$2" -ge 2 ]; then
        echo "second kept table" >"$(old_of "$1" 2)"
        cp "$(old_of "$1" 2)" "$CASE/second"
        expected=$(old_of "$1" 3)
    fi
    run "$1"
    succeeded
    same_file "$CASE/settings" "$(settings_of "$1")"
    same_file "$CASE/tuned" "$expected"
    says "$expected"
    [ "$2" -lt 1 ] || same_file "$CASE/first" "$(old_of "$1")"
    [ "$2" -lt 2 ] || same_file "$CASE/second" "$(old_of "$1" 2)"
    absent "$(dest_of "$1")/routing.md"
    exact "$(dest_of "$1")"
}

both_tuned() { # language of the installed SKILL.md, or "none" without one
    lang=$1
    [ "$lang" = none ] && lang=en
    old_install claude 1982ea5 "$lang"
    dest=$(dest_of claude)
    cp "$BASE/old/1982ea5/claude/routing.md" "$BASE/old/1982ea5/fr/claude/repartition.md" "$dest/"
    tune "$dest/routing.md" routing.md
    tune "$dest/repartition.md" repartition.md
    [ "$1" = none ] && rm "$dest/SKILL.md"
    other=repartition.md
    [ "$lang" = fr ] && other=routing.md
    run claude
    succeeded
    same_file "$CASE/$(table_of "$lang")" "$(settings_of claude)"
    same_file "$CASE/$other" "$(old_of claude)"
    says "$(settings_of claude)"
    says "$(old_of claude)"
    absent "$dest/routing.md"
    absent "$dest/repartition.md"
    exact "$dest"
}

# The only tuned table is not the one SKILL.md names: it must not become the
# settings file.
tuned_not_in_force() {
    old_install claude 1982ea5 en
    dest=$(dest_of claude)
    cp "$BASE/old/1982ea5/fr/claude/repartition.md" "$dest/"
    tune "$dest/repartition.md" tuned
    run claude
    succeeded
    absent "$(settings_of claude)"
    same_file "$CASE/tuned" "$(old_of claude)"
    says "$(old_of claude)"
    absent "$dest/routing.md"
    absent "$dest/repartition.md"
    exact "$dest"
}

# twice: the second run of the same command leaves HOME as the first did.
twice() {
    run claude codex gemini
    succeeded
    first=$(snapshot "$H")
    run claude codex gemini
    succeeded
    unchanged "$H" "$first"
}

twice_fresh() {
    twice
    for tool in $TOOLS; do
        exact "$(dest_of "$tool")"
    done
}

twice_tuned() {
    old_install claude 1982ea5 en
    tune "$(dest_of claude)/routing.md" tuned
    twice
    same_file "$CASE/tuned" "$(settings_of claude)"
    exact "$(dest_of claude)"
}

twice_with_settings() {
    mkdir "$H/.aiguillage"
    for tool in $TOOLS; do
        echo "settings of $tool" >"$(settings_of "$tool")"
        cp "$(settings_of "$tool")" "$CASE/$tool"
    done
    twice
    for tool in $TOOLS; do
        same_file "$CASE/$tool" "$(settings_of "$tool")"
        exact "$(dest_of "$tool")"
    done
}

french_accepted() { # flag, equals or env
    run claude
    succeeded
    plain=$(($(wc -l <"$CASE/out")))
    rm -rf "$H/.claude"
    case "$1" in
        flag) run --lang fr claude ;;
        equals) run --lang=fr claude ;;
        env)
            XLANG=fr
            run claude
            ;;
    esac
    succeeded
    exact "$(dest_of claude)"
    no_user_folder
    lines=$(($(wc -l <"$CASE/out")))
    [ "$lines" -eq $((plain + 1)) ] ||
        die "expected one line more than without French ($((plain + 1))), found $lines: $(said)"
    grep -qi 'language' "$CASE/out" ||
        die "expected a line about the language of the user, found: $(said)"
}

other_language_refused() { # flag, equals or env
    before=$(snapshot "$H")
    case "$1" in
        flag) run --lang de claude ;;
        equals) run --lang=de claude ;;
        env)
            XLANG=de
            run claude
            ;;
    esac
    refused
    says "unknown language: de"
    unchanged "$H" "$before"
}

foreign_files_stay() {
    old_install codex 1982ea5 en
    dest=$(dest_of codex)
    mkdir -p "$dest/routing"
    for file in notes.txt "my notes.md" agents/mine.yaml routing/mine.md; do
        echo "not from the project: $file" >"$dest/$file"
    done
    cp -R "$dest" "$CASE/before"
    run codex
    succeeded
    for file in notes.txt "my notes.md" agents/mine.yaml routing/mine.md; do
        same_file "$CASE/before/$file" "$dest/$file"
        rm "$dest/$file"
    done
    exact "$dest"
}

linked_folder() { # the tool whose folder is a link
    # The folder pointed to holds a tuned old install, and so do the other
    # tools: any step taken before the refusal shows.
    for tool in $TOOLS; do
        old_install "$tool" 1982ea5 en
        tune "$(dest_of "$tool")/routing.md" "$tool"
    done
    link=$(dest_of "$1")
    mv "$link" "$CASE/target" && ln -s "$CASE/target" "$link" || die "setup: cannot make the link"
    home_before=$(snapshot "$H")
    target_before=$(snapshot "$CASE/target")
    run claude codex gemini
    refused
    says "$link"
    [ -L "$link" ] || die "expected $link to remain a link"
    unchanged "$CASE/target" "$target_before"
    unchanged "$H" "$home_before"
}

through_a_pipe() {
    pipe "$BASE/good.tar.gz" claude codex gemini
    succeeded
    for tool in $TOOLS; do
        exact "$(dest_of "$tool")"
    done
}

bad_archive() { # file name in BASE
    old_install claude 1982ea5 en
    tune "$(dest_of claude)/routing.md" tuned
    before=$(snapshot "$H")
    pipe "$BASE/$1" claude codex gemini
    refused
    unchanged "$H" "$before"
}

custom_homes_fresh() {
    XCC="$CASE/my claude config"
    XCH="$CASE/my codex home"
    run claude codex
    succeeded
    for tool in claude codex; do
        exact "$(dest_of "$tool")"
    done
    no_user_folder
    absent "$H/.claude"
    absent "$H/.codex"
}

custom_homes_tuned() {
    XCC="$CASE/my claude config"
    XCH="$CASE/my codex home"
    for tool in claude codex; do
        old_install "$tool" 1982ea5 en
        tune "$(dest_of "$tool")/routing.md" "$tool"
    done
    run claude codex
    succeeded
    # Spelled out: CLAUDE_CONFIG_DIR is set, and the table still goes to HOME.
    same_file "$CASE/claude" "$H/.aiguillage/claude-code.md"
    absent "$XCC/aiguillage.md"
    for tool in claude codex; do
        same_file "$CASE/$tool" "$(settings_of "$tool")"
        says "$(settings_of "$tool")"
        exact "$(dest_of "$tool")"
    done
    absent "$H/.claude"
    absent "$H/.codex"
}

cut_script() { # run or pipe
    for folder in .claude .codex .gemini; do
        mkdir "$H/$folder"
    done
    # Drop the last line that is not blank: the one that calls everything.
    awk '{ line[NR] = $0 } /[^[:space:]]/ { last = NR }
        END { for (i = 1; i < last; i++) print line[i] }' "$INSTALL" >"$CASE/src/install.sh"
    [ -s "$CASE/src/install.sh" ] || die "setup: the cut script is empty"
    before=$(snapshot "$H")
    case "$1" in
        run) run claude codex gemini ;;
        pipe) pipe "$BASE/good.tar.gz" claude codex gemini ;;
    esac
    unchanged "$H" "$before"
    [ ! -s "$CASE/out" ] || die "expected no output, found: $(said)"
}

run_case "01 fresh install of the three tools" fresh_install
run_case "02 no tool named: only the tools found" only_found_tools
for commit in $OLD_COMMITS; do
    for lang in en fr; do
        for tool in $TOOLS; do
            run_case "03 untuned update: $tool $lang $commit" untuned_update "$tool" "$commit" "$lang"
        done
    done
done
run_case "04 tuned English table moves to the settings file" tuned_moves en
run_case "05 tuned French table moves to the settings file" tuned_moves fr
run_case "06 settings exist: table kept as claude-code.old.md" settings_already_there claude 0
run_case "06 settings exist: table kept as claude-code.old-2.md" settings_already_there claude 1
run_case "06 settings exist: table kept as claude-code.old-3.md" settings_already_there claude 2
run_case "06 settings exist: table kept as codex.old.md" settings_already_there codex 0
run_case "06 settings exist: table kept as antigravity.old.md" settings_already_there gemini 0
run_case "07 both tables tuned, English in force" both_tuned en
run_case "07 both tables tuned, French in force" both_tuned fr
run_case "07 both tables tuned, no SKILL.md: routing.md wins" both_tuned none
run_case "07 tuned table not in force stays out of the settings" tuned_not_in_force
run_case "08 twice: fresh install" twice_fresh
run_case "08 twice: tuned update" twice_tuned
run_case "08 twice: existing settings untouched" twice_with_settings
run_case "09 --lang fr accepted" french_accepted flag
run_case "09 --lang=fr accepted" french_accepted equals
run_case "09 AIGUILLAGE_LANG=fr accepted" french_accepted env
run_case "09 --lang de refused" other_language_refused flag
run_case "09 --lang=de refused" other_language_refused equals
run_case "09 AIGUILLAGE_LANG=de refused" other_language_refused env
run_case "10 a file never shipped stays" foreign_files_stay
for tool in $TOOLS; do
    run_case "11 linked folder ($tool): nothing changes" linked_folder "$tool"
done
run_case "12 install through a pipe from an archive" through_a_pipe
run_case "13 archive without the skill" bad_archive noskill.tar.gz
run_case "13 file that is not an archive" bad_archive garbage.tar.gz
run_case "13 download that fails" bad_archive missing.tar.gz
run_case "14 custom homes with spaces: fresh install" custom_homes_fresh
run_case "14 custom homes with spaces: tuned tables" custom_homes_tuned
run_case "15 cut script runs nothing: from a file" cut_script run
run_case "15 cut script runs nothing: from a pipe" cut_script pipe

printf '%s passed, %s failed, %s cases\n' "$PASSED" "$FAILED" $((PASSED + FAILED))
[ "$FAILED" -eq 0 ]
