#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."
report=${1:-reports/after.md}
mkdir -p "$(dirname "$report")"
log=$(mktemp)
trap 'rm -f "$log"' EXIT

{
    echo '# Результаты проверок'
    echo
    if [[ -n ${GITHUB_ACTIONS:-} ]]; then
        echo "GitHub Actions, commit \`${GITHUB_SHA}\`."
    else
        echo 'Локальный запуск.'
    fi
    echo
    echo 'Пути внутри проекта указаны от его корня.'
    echo
    echo '```text'
    python --version
    java -version 2>&1
    echo '```'
} > "$report"

check() {
    local title=$1 status line
    shift
    echo "$title"
    if "$@" > "$log" 2>&1; then
        status=0
    else
        status=$?
    fi
    cat "$log"
    {
        printf '\n## %s\n\n`%s`\n\nКод возврата %s.\n' "$title" "$*" "$status"
        if [[ -s "$log" ]]; then
            printf '\n```text\n'
            while IFS= read -r line || [[ -n "$line" ]]; do
                printf '%s\n' "${line//"$PWD"/.}"
            done < "$log"
            printf '```\n'
        else
            printf '\nВывод пуст.\n'
        fi
    } >> "$report"
    return "$status"
}

check '1. Black' black --check --diff --workers 1 src tests vulture_whitelist.py
check '2. Flake8' flake8 -j 1 --extend-ignore=CCR001 src
check '3. Когнитивная сложность' flake8 -j 1 --select=CCR001 --max-cognitive-complexity=7 src
check '4. Pyrefly' pyrefly check
check '5. Vulture, src' vulture src vulture_whitelist.py
check '5. Vulture, tests' vulture tests vulture_whitelist.py
check '6. Bandit, src' bandit -r src -f txt
check '6. Bandit, tests' bandit -r tests -c bandit-tests.yaml -f txt
check '7. pytest' python -m pytest -q
