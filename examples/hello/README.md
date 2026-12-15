# Hello

[Українською](README.uk.md)

In this folder, run `source ../../nbte/c/qnx-build.sh` in Bash, then `qnx_exe hello hello.c`.

Copy `hello` to QNX and run `./hello` in a shell. This program has no Apps entry or buttons.
It prints the argument count, program name and process ID, then lists entries under `/fs` if it can open it.

The SDK helper `qm_dirent_name` from `qnxmini.h` reads each name returned by `readdir`.
The program deliberately exits with status 7.

[SDK guide](../../README.md)
