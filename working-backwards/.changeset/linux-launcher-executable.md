---
"working-backwards": patch
---

Mark the Linux desktop entry, shell installer and terminal wrapper executable in Git, so double-clicking the desktop entry after a clone or ZIP download opens the installer terminal instead of doing nothing. The desktop entry also starts through `python3` with an `Exec` line free of backslashes, so Thunar (XFCE) no longer closes the terminal immediately with a shell syntax error.
