"""Dry-run 대상 앱. 실제 과제가 공개되면 이 파일만 교체합니다."""
import sys


def main(argv):
    if len(argv) != 3:
        print("usage: app.py <a> <op> <b>")
        return 1
    a, op, b = argv
    try:
        x, y = float(a), float(b)
    except ValueError:
        print("numbers only")
        return 1
    if op == "+":
        result = x + y
    elif op == "-":
        result = x - y
    else:
        print(f"unknown operator: {op}")
        return 1
    print(int(result) if result == int(result) else result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
