#!/bin/bash

i=0
for arg in "${@}"; do
    printf "argv[%d]: %q\n" "${i}" "${arg}"
    ((i++))
done

if [ -t 0 ]; then
    exec bash -i
else
    printf "No TTY attached; inspect /mnt/scratch and run 'kill %d' or exit subshell.\n" "$$"
    exec bash -i </dev/tty >/dev/tty 2>&1
fi
