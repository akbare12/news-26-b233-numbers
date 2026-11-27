#!/usr/bin/env python3
"""Entry point for the make.fun news-image-20261126 bounty (trial b233).

Revision r1 (28 Nov): no logic change — the image fixes (UTC label,
card 11 source, region-bar labels, footer date) live in gen.py; this
file still only copies the committed entry.png to MAKEFUN_OUTPUT_DIR.

The page itself is rendered at build time by gen.py (Pillow) into
entry.png, which is committed in this repository. This file is the
runtime entry point and is deliberately standard-library only: the
grader runs it in an environment with no third-party packages, so it
must not import Pillow, numpy, or anything beyond os / shutil /
hashlib. All it does is copy the committed entry.png into the output
directory the grader provides via MAKEFUN_OUTPUT_DIR, with a plain
readable file mode (0644) so the scorer can read it as another user.
"""
import hashlib
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        sys.stderr.write("missing entry.png next to main.py\n")
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    os.chmod(dst, 0o644)
    if os.path.getsize(dst) != os.path.getsize(src):
        sys.stderr.write("copied file size mismatch\n")
        return 1
    digest = hashlib.sha256(open(dst, "rb").read()).hexdigest()
    src_digest = hashlib.sha256(open(src, "rb").read()).hexdigest()
    if digest != src_digest:
        sys.stderr.write("copied file hash mismatch\n")
        return 1
    print("wrote %s (%d bytes, sha256 %s, mode 0644)"
          % (dst, os.path.getsize(dst), digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
