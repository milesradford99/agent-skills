# Example: a learning ladder for Linux

A worked ladder for "I want to understand how Linux works well enough to read kernel code and reason about what my system is doing". Depth: Rebuild, shared building. It shows how the seed was chosen, the bones, the pressures as steps, a detour kept on purpose, the bridges, and two steps written out in full the way a session would run them. Adapt it; don't copy it. Another goal (a Linux admin, a driver writer) changes where it starts, where it ends and how deep each step goes.

Dates and versions were checked in 2026-12 against kernel.org's historic release notes (`RELNOTES-0.01`), the Linux Foundation's kernel history report, MIT's xv6 pages and the Git repository. Where a date is approximate it says so. Re-check before quoting anything as exact.

## Choosing the seed

| Candidate | For | Against |
|---|---|---|
| Linux 0.01 (17 Sept 1991; 10,239 lines, 88 files) | It is literally the first Linux | Tied to the 386 (its notes say it is not portable and uses 386 task switching); needed Minix to build; pre-modern C and assembly. Linux's ideas were already old: it was a Unix clone |
| Unix V6 (1975), read through xv6 | The ideas Linux copied, in a system small enough to read in a few weeks; xv6 is MIT's re-implementation of V6 in modern C for RISC-V, with a book | It isn't Linux; Linux's own story (portability, scale, networking, many CPUs, many people) is missing |
| A toy written from scratch | Smallest possible, fits the learner exactly | No real artifact to check against |

**Chosen:** two parts. Part 1 rebuilds the Unix ideas in a toy, checked against xv6 and V6 (the bones come from here). Part 2 is Linux's own story, starting at 0.01, read rather than rebuilt in full (with small toy experiments where a trade-off is best felt, as in steps 9 and 12), because by then the learner recognizes its parts. The toy starts as a user-space simulation (a C program that "boots" and schedules fake processes) so step 0 isn't a week of toolchain setup; moving it to QEMU is offered as an option at the end of part 1.

## Bones (fixed from the seed to today)

1. **The system call boundary.** User programs ask; the kernel decides. Appears at step 2.
2. **The process**, created by `fork` and given a new program by `exec`, in a tree. Step 3 and step 6.
3. **Everything is a file**, reached through a file descriptor: disks, terminals, pipes, later sockets. Step 5, reappearing at steps 6 and 10.
4. **Don't break user space.** A rule Linux holds to: kernel changes must not break existing programs. It explains why old interfaces survive next to new ones. Named at step 7, felt at every bridge.

## The ladder

| # | Pressure: what the last version couldn't do | Answer | Cost, roads not taken | Bridge to modern Linux |
|---|---|---|---|---|
| 0 | (Seed) A machine that runs exactly one program, start to finish | A loop that runs one program | | |
| 1 | Running another program means restarting the machine by hand | A resident monitor that loads a program, runs it, takes control back (batch systems, 1950s–60s) | Programs still trust each other completely | |
| 2 | One buggy program overwrites the monitor and takes everything down | Two privilege modes and a single door between them: the system call | Every request now crosses the door, which costs time. Alternative: trust plus restart (what early batch systems did) | `arch/*/entry` code; the syscall table |
| 3 | One long program makes every interactive user wait | A timer interrupt, saved and restored context, a scheduler: time-sharing (CTSS, early 1960s) | Context switches cost time; how long a slice should be has no right answer | `kernel/sched/` |
| 4 | Processes still see and overwrite each other's memory | Address spaces through paging: each process gets its own view (xv6 uses paging; the original V6 on the PDP-11 used segmentation and swapped whole processes) | Page tables cost memory and lookups; hardware support (MMU) becomes required | `mm/` |
| 5 | Data vanishes when a program ends; disks are raw blocks | Files: named byte streams, directories, inodes; one interface for every device | Unix chose untyped byte streams over record-structured files (the mainframe way) | `fs/`, the VFS layer |
| 6 | Programs can't be combined; every tool reinvents everything | `fork`/`exec`, a shell as an ordinary program, and pipes (added to Unix in 1973) | `fork` copies a whole process to then replace it; later fixed with copy-on-write | `kernel/fork.c`, `fs/exec.c`, `fs/pipe.c` |
| **Group A end** | | Toy shell runs `ls \| wc`. Read the same ideas in xv6 | | Option: port the toy to QEMU |
| 7 | 1991: a student in Helsinki wants a free Unix for a new 386 PC; Minix is a teaching system, limited by design and license | Linux 0.01: a Unix-like kernel for the 386, posted to an FTP server | Not portable, needed Minix to build. Read `RELNOTES-0.01` and the August 1991 comp.os.minix announcement | Read 0.01's `kernel/sched.c` and `kernel/fork.c`; find steps 3 and 6 in it |
| 8 | Can't build itself; programs bigger than RAM don't run on 4 MB machines | Self-hosting (0.11, Dec 1991); paging to disk (0.12, Jan 1992) | Disk is thousands of times slower than RAM; thrashing appears | `mm/swap*.c`, `mm/vmscan.c` |
| 9 | **Detour kept on purpose:** where should drivers live? Jan 1992, Tanenbaum's "LINUX is obsolete" post argues for a microkernel | Linux stays monolithic: drivers in the kernel, calls are function calls | Monolithic: a driver bug can crash the kernel. Microkernel: messages cost time. Toy experiment: move one "driver" behind a message queue and measure | Microkernels won elsewhere (QNX, seL4); Linux took some of the idea back later (FUSE, user-space drivers) |
| 10 | Machines need to talk to each other | TCP/IP (first in 0.98, 1992; 1.0 in March 1994 was the first production release); sockets as file descriptors (bone 3 again) | A huge new subsystem inside the kernel | `net/` |
| 11 | One kernel has to run on thousands of different PCs; distributions can't build every driver in | Loadable modules (mid-1990s; overhauled in 2.0) | Module and kernel versions must match; a module runs with full kernel privileges | `kernel/module/`, `lsmod` |
| 12 | Machines with two CPUs; the kernel assumed only one runs at a time | SMP in 2.0 (June 1996), first with one big kernel lock, then decades of finer locks | One big lock is correct and simple but leaves CPUs waiting. Toy: two threads in the scheduler, see the race, add one lock, measure contention | `kernel/locking/`, RCU |
| 13 | The pressure becomes people: thousands of contributors, patches by email | Maintainer hierarchy; BitKeeper (2002); after its free license ended, Git (first commit 7 April 2005) | Architecture follows organization: the `MAINTAINERS` file is part of the design | `MAINTAINERS`; a separate ladder: learn Git by rebuilding it |
| **Group B end** | | Pick one modern subsystem; trace one system call (`read`) from user space to the disk, naming the step each layer came from | | |

**Left out, for later ladders if the goal needs them:** containers (namespaces and cgroups), eBPF, io_uring, Rust in the kernel, real-time. Each fits as a step with the same shape: what couldn't be done, the answer, the cost.

**Why this order:** protection (2) before time-sharing (3), because switching between programs that can corrupt each other is pointless; memory isolation (4) before files (5), because files are shared data and isolation makes sharing a deliberate act. Part 2 follows history closely, because Linux's pressures arrived in roughly the order that forced them.

## Step 2, written out

**Scene.** In the toy, two programs run one after the other. Program B has a bug: it writes past its array. Run it: the monitor's table of programs is overwritten, and program C never starts. In 1950s batch systems an operator would notice and restart the machine.

**Ask.** "B's bug destroyed the monitor. How would you stop a program from touching the monitor, while still letting it ask the monitor to do things?" Typical guesses, all useful:
- "Check every memory write in software." That is what an interpreter does; correct, and far too slow for every instruction. Tell them it was tried (interpreted and checked systems) and why hardware took over.
- "Put the monitor somewhere programs can't reach." Half of the answer: the reach has to be enforced by hardware.
- "Let programs only call the monitor through specific functions." The other half: the system call.

**Reveal.** The CPU gets two modes. In user mode, some instructions and some memory are off limits, and breaking that traps into the kernel. The only way up is one instruction that jumps to a fixed kernel entry point: the system call. The kernel then checks what was asked. Cost: every request now crosses that boundary, which is why system calls are counted and batched in performance work to this day.

**Build.** In the simulation: a `mode` flag, a memory range marked kernel-only, a `syscall(n, args)` that is the only function allowed to flip the mode. Two calls to start: `write` and `exit`.

**Break it.**
1. Let user code flip `mode` itself. Predict: B can now overwrite the monitor again. Run: it does.
2. Let `syscall` skip checking its arguments. Predict: a program passes a pointer into kernel memory and reads it. Run: it does. (This is a real class of kernel bug, still found today.)

**Bridge.** In modern Linux the entry point is in `arch/x86/entry/` (or the equivalent for each architecture), and there are a few hundred system calls in the syscall table. Bone 1 is now in place; every later step will either add a system call or change what happens behind one.

**Trade-offs.** Each road as a trade, not a name:
- *Trust plus restart* (early batch systems): no hardware needed and no cost per request; one bug takes down every job, which was tolerable with one operator and one job at a time and stops being tolerable once many users share the machine.
- *Check every write in software* (an interpreter): fine-grained and needs no special CPU; every instruction pays for the check, far too slow for whole programs.
- *Hardware modes plus a system call* (chosen): checking is nearly free and enforced, so a buggy program can't touch the kernel; it gives up portability to CPUs without the support and pays a boundary crossing on every request. It won because time-sharing made one program's crash everyone's problem, and the hardware cost was paid once in silicon.

**Check.** "In two sentences: why can't the program just call kernel functions directly?" Transfer: "Your toy has no timer yet. What can a program still do to the others, despite step 2?" (Answer: never give up the CPU, which is step 3's wall.)

## Step 9, the detour, written out

**Scene.** January 1992. Linux is a few months old. Andrew Tanenbaum, author of Minix and of the textbook Linus learned from, posts "LINUX is obsolete" to comp.os.minix: a monolithic kernel is a step back to the 1970s, and microkernels are the future. The thread is public and still readable.

**Ask.** "Your toy's 'disk driver' is a function inside the kernel. Tanenbaum says it should be a separate process the kernel talks to by messages. What would you gain, and what would it cost? Which would you pick for a 386 in 1992?"

**Reveal.** Both sides, from the thread itself: isolation and portability for the microkernel; speed and simplicity of a working system now for the monolith. Linux stayed monolithic and later took parts of the other idea back (loadable modules, FUSE, user-space drivers). Microkernels went on to win where isolation matters most (QNX in cars and devices, seL4 with its formal proof).

**Build and break.** Move the toy's disk driver behind a message queue. Measure a thousand reads both ways. Then crash the driver in both versions: which one takes the kernel down?

**Why keep a detour.** The learner sees that the winning design was a trade with a known cost, not the only answer. That is the judgment they need when they meet the next "why is it done this way?"
