import os
import tempfile

# The exact line judged for this bounty. It is 101 characters,
# inside the 200-character gate, single-line, and written verbatim.
LINE = 'I only need one more dependency: the one that removes the other 4,000 and apologizes to the lockfile.'
LIMIT = 200


def main():
    line = LINE.strip()
    assert "\n" not in line, "entry must be one line"
    assert 1 <= len(line) <= LIMIT, f"line is {len(line)} chars, limit {LIMIT}"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    payload = (line + "\n").encode("utf-8")
    dest = os.path.join(out_dir, "entry.txt")
    # Atomic write: write to a temp file in the same directory, flush and
    # fsync, set deterministic 0644 permissions, then os.replace() so a
    # reader never sees a partial entry.txt and a crash cannot truncate
    # a previously good file.
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(payload)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, dest)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except FileNotFoundError:
            pass
        raise
    # Read-back validation: confirm the bytes on disk are exactly the
    # intended payload (guards against short writes / encoding drift).
    with open(dest, "rb") as f:
        written = f.read()
    assert written == payload, (
        f"entry.txt mismatch: wrote {len(payload)} bytes, "
        f"read back {len(written)} bytes"
    )


if __name__ == "__main__":
    main()
