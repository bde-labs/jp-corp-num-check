import os
import sys


def sums(base: bytes) -> tuple:
    odd_sum = 0
    even_sum = 0
    for position, byte in enumerate(reversed(base), 1):
        if position % 2:
            odd_sum += byte - 0x30
        else:
            even_sum += byte - 0x30
    return odd_sum, even_sum, even_sum * 2 + odd_sum


def judge(data: bytes) -> tuple:
    if len(data) == 65:
        return 1, b"error too-large\n"
    if data.endswith(b"\n"):
        data = data[:-1]
    if any(byte < 0x30 or byte > 0x39 for byte in data):
        return 1, b"error bad-char\n"
    if len(data) != 13:
        return 1, b"error bad-length\n"
    if data[0] - 0x30 != 9 - sums(data[1:])[2] % 9:
        return 1, b"error bad-check\n"
    return 0, b"jp-corp " + data + b"\n"


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if len(argv) != 1 or (argv[0].startswith("-") and argv[0] not in ("-", "-h", "--help")):
        sys.stderr.write("usage: jp-corp-num-check <file>\n")
        return 2
    path = argv[0]
    if path in ("-h", "--help"):
        sys.stdout.write("jp-corp-num-check <file>\nCheck one saved 13-digit Japanese corporate number.\n")
        return 0
    try:
        if path == "-":
            data = sys.stdin.buffer.read(65)
        elif os.path.islink(path):
            sys.stdout.buffer.write(b"error symlink\n")
            return 1
        else:
            fd = os.open(path, os.O_RDONLY)
            try:
                data = os.read(fd, 65)
            finally:
                os.close(fd)
    except OSError:
        sys.stdout.buffer.write(b"error unreadable\n")
        return 1
    status, output = judge(data)
    sys.stdout.buffer.write(output)
    return status


if __name__ == "__main__":
    sys.exit(main())
