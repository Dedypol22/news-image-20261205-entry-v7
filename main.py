#!/usr/bin/env python3
"""Runtime for make.fun news-image-20261205 v7.

Copies the bundled entry.png to the requested output location.
Standard library only; the source image is always resolved from this
program's own directory, never from the process working directory.
"""

import os
import shutil
import sys


def main(argv):
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")

    if len(argv) > 1 and argv[1]:
        dest = argv[1]
    elif os.environ.get("MAKEFUN_OUTPUT_DIR"):
        dest = os.path.join(os.environ["MAKEFUN_OUTPUT_DIR"], "entry.png")
    else:
        dest = os.path.join("/output", "entry.png")

    parent = os.path.dirname(os.path.abspath(dest))
    os.makedirs(parent, exist_ok=True)
    shutil.copyfile(source, dest)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
