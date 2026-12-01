retropie-helpers -- Tools
=========================
This folder is a collection of standalone tools that don't need to be run on a
regular basis.  They're treated as one-offs, hence why they're not part of the
:code:`rph` front door into the main toolset.

:code:`setup-tmpfs.py`
----------------------
This is a script that helps set up a :code:`tmpfs` mount.  To set up the mount,
you'll need to provide a user, group, size, and mount point.  This script with
*try* to guess values if you don't provide them, but this should be
sanity-checked.

The script will need permissions to write :code:`/etc/fstab`, which means
you'll ultimately need to run it with :code:`sudo` (e.g.,
:code:`sudo python3 setup-tmpfs.py --execute`).  The :code:`--check` flag will
also verify any current entry to see if it matches what the script will write
to :code:`/etc/fstab`.  If you provide the :code:`--execute` flag, it will
*always* do the sanity check and refuse to proceed if that fails.

Before writing to :code:`/etc/fstab`, it will make a backup of
:code:`/etc/fstab` with a timestamped filename.

.. code:: bash

    $ ls -l /etc/fstab*
    -rw-r--r-- 1 root root 1783 Nov  9 21:08 /etc/fstab
    -rw-r--r-- 1 root root 1781 Nov  9 17:31 /etc/fstab.bak
    $ sudo python3 tools/setup-tmpfs.py --execute
    Guessing tmpfs size...
        ...detected 32 GB...
        ...reserving 16 for tmpfs
    Guessing username...
        ...running as root...
        ...sudo running as pi...
    Guessing group...
        ...running as root...
        ...running with gid 1000
    Checking /etc/fstab...
        ...backing up to /etc/fstab.20261109-210930
    Verifying that mount point exists...
        ...mount point already exists
    $ ls -l /etc/fstab*
    -rw-r--r-- 1 root root 1900 Nov  9 21:09 /etc/fstab
    -rw-r--r-- 1 root root 1783 Nov  9 21:08 /etc/fstab.20261109-210930
    -rw-r--r-- 1 root root 1781 Nov  9 17:31 /etc/fstab.bak

If your system can't boot after running this script, the backup file can be
used to restore the working :code:`/etc/fstab`.

:code:`stub-emu.sh`
-------------------
This is a script to debug any tools and your pipeline settings.  It will slurp
any arguments and give you a :code:`bash` shell so that you can examine the
work directories and their temporary files.

.. code:: bash

    $ rph launch retroarch retropie-helpers/tools/stub-emu.sh /opt/retropie/emulators/retroarch/bin/retroarch -L /opt/retropie/libretrocores/lr-mgba/mgba_libretro.so --config /opt/retropie/configs/gba/retroarch.cfg "/home/pi/RetroPie/roms/gba/Getting Around It with Pheasant Birdy.zip"
    argv[0]: /opt/retropie/emulators/retroarch/bin/retroarch
    argv[1]: -L
    argv[2]: /opt/retropie/libretrocores/lr-mgba/mgba_libretro.so
    argv[3]: --config
    argv[4]: /opt/retropie/configs/gba/retroarch.cfg
    argv[5]: /home/pi/RetroPie/roms/gba/Getting\ Around\ It\ with\ Pheasant\ Birdy.zip
    argv[6]: --appendconfig
    argv[7]: /dev/shm/ra_save_override_gba_16073.cfg
    $ cat /dev/shm/ra_save_override_gba_16073.cfg
    savefile_directory = "/home/pi/saves/gba"
    $ exit
    exit


It can also be used with individual tools if you don't want to test your whole
pipeline.  Because :code:`stub-emu.sh` is treated as the actual final command
being executed, once you exit your shell any temporary files are cleaned up
like normal.

.. code:: bash
    $ rph xdelta-patcher --rom ~/RetroPie/roms/ps2/Tales\ of\ Destiny\ 2\ \(Japan,\ Asia\).iso -- retropie-helpers/tools/stub-emu.sh
    argv[0]: /dev/shm/16084/Tales\ of\ Destiny\ 2\ \(Japan\,\ Asia\).iso
    $ ls -l /dev/shm/16084/
    total 3158356
    -rw-rw-r-- 1 pi pi 3234154496 Nov 30 21:35 'Tales of Destiny 2 (Japan, Asia).iso'
    $ exit
    exit
    $ ls -l /dev/shm/16084
    ls: cannot access '/dev/shm/16084': No such file or directory
