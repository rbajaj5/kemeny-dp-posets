"""Log the outcome of the existing Linux runtime check in the reduced program only."""
from pathlib import Path

src = Path("LengthControl_compiled.c").read_text()
line = "ssize_t r = process_vm_readv(getpid(), &local_iov, 1, &remote_iov, 1, 0);"
if src.count(line) != 1:
    raise ValueError("Unexpected generated runtime")
debug = r"""
    { int saved = errno;
      fprintf(stderr, "runtime literal check returned %zd (%s)\n",
              r, r < 0 ? strerror(saved) : "ok");
      errno = saved; }
"""
Path("LengthDiagnostic.c").write_text(src.replace(line, line + debug))
