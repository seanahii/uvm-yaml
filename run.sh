#!/bin/sh
# Запуск ассемблера и тестов УВМ.
#   ./run.sh asm <program.yaml> <out.bin> [--test]
#   ./run.sh test
set -e
cd "$(dirname "$0")"
PYTHON="${PYTHON:-python3}"
export PYTHONPATH=src

cmd="$1"
[ $# -gt 0 ] && shift
case "$cmd" in
  asm)  exec "$PYTHON" src/asm.py "$@" ;;
  test) exec "$PYTHON" -m unittest discover -s tests -v ;;
  *)
    echo "Использование: $0 {asm|test} [аргументы]" >&2
    exit 2
    ;;
esac
