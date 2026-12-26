# The one-page report

**English** | [Deutsch](de/REPORT.md)

`lsdsk report` prints this page, and the exit code follows the findings.

Nothing has to be selected and no subcommand has to be guessed, so
somebody who does not yet know what is wrong does not have to know what to ask
for. What is wrong comes first, so stopping after the first screen still shows
everything actionable, and each section is also a command of
its own, listed in [COMMANDS.md](COMMANDS.md#commands), for when you already know
which one you want.

```
lsdsk <version>  linux-sas-hba   19 disks on 5 controllers

    PROBLEMS      7 warning   7 hint
 !  /dev/nvme0n1  SAMSUNG MZVPV512HDGL-00000 logged 2 media errors
 !  /dev/sdc      Samsung SSD 870 EVO 4TB has 99345 interface CRC errors
 !  /dev/sdd      Samsung SSD 870 EVO 4TB has 2179485 interface CRC errors
 !  /dev/sde      Samsung SSD 870 EVO 500GB has 430 interface CRC errors
 !  /dev/sdj      Samsung SSD 870 EVO 4TB has 462640 interface CRC errors
 !  /dev/sdl      Hitachi HDS722020ALA330 has 4 reallocated sectors
                  and 8 more, run `lsdsk findings`

Topology on linux-sas-hba
showing storage and the bridges above it; --tree-density to change the detail level
legacy = no PCIe capability
linux-sas-hba   2 root complexes (0000:00, 0000:ff)   root ports to PCIe Gen3x8   95 PCI devices
   └─┬ root complex 0000:00
     │     address       capable                running                name
     ├─┬── 0000:00:01.0  Gen3x4 (3.94 GB/s)     Gen3x4 (3.94 GB/s)     Intel Corporation Xeon E7 v2/Xeon E5 v2/Core i7 PCI Express Ro>
     │ └── 0000:05:00.0  Gen3x4 (3.94 GB/s)     Gen3x4 (3.94 GB/s)     Samsung Electronics Co Ltd NVMe SSD Controller SM951/PM951
     │     device        model                         size  kind  bus   port    disk    link    temp  worn
!    │     /dev/nvme0n1  SAMSUNG MZVPV512HDGL-00000  477GiB  SSD   NVME  Gen3x4  Gen3x4  Gen3x4   39C   59%
     │     address       capable                running                name
     ├─┬── 0000:00:03.0  Gen3x8 (7.88 GB/s)     Gen3x8 (7.88 GB/s)     Intel Corporation Xeon E7 v2/Xeon E5 v2/Core i7 PCI Express Ro>
~    │ └── 0000:03:00.0  Gen4x8 (15.75 GB/s)    Gen3x8 (7.88 GB/s)     Broadcom / LSI Fusion-MPT 12GSAS/PCIe Secure SAS38xx
     │     device        model                         size  kind  bus   port    disk    link    temp  worn
~    │     /dev/sda      Samsung SSD 870 EVO 4TB     3.6TiB  SSD   SATA  >= 6G   6G      6G       36C    1%
~    │     /dev/sdb      Samsung SSD 870 EVO 500GB   466GiB  SSD   SATA  >= 6G   6G      6G       30C    2%
     │     ...

Controllers on linux-sas-hba        ...
Disks on linux-sas-hba              ...
Filesystems on linux-sas-hba        ...
Disk health on linux-sas-hba        ...
SMART attributes on linux-sas-hba   ...
mainboard not named by firmware   13 ports   2 free   ...
Counter trends on linux-sas-hba     ...
Findings on linux-sas-hba           ...
```

The first line names the machine and the lsdsk build that drew the page, so a
copy pasted into a ticket says which version produced it; `<version>` stands for
yours.

Three speeds per drive, because they answer different questions. `port` is what
the seat can give, `disk` is what the drive can do, and `link` is what the two
of them actually agreed on. An orange `disk` means the drive cannot use the port
it occupies, which is a placement question. A red `link` means both ends could
have gone faster and did not, which is a fault. Where nobody could read what the
port can give, but the link runs at the drive's own maximum, `port` reads
`>= 6G`: the running link proves the port can do at least that much, and a line
under the table says so. It is never used to judge the link.

The filesystems section follows the disks and says how full each filesystem on those disks is and how
scattered its free space is (`frag`); `lsdsk filesystems` prints it alone.
