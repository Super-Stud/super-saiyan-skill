import json
import sys
from pathlib import Path


def convert(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    columns = lines[0].split(",")
    return [
        dict(zip(columns, line.split(",")))
        for line in lines[1:] if line
    ]


if __name__ == "__main__":
    print(json.dumps(convert(Path(sys.argv[1])), ensure_ascii=False))
