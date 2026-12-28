---
type: Reference
title: Tier 0.1 — ELF, Linkers & Loaders (Deep-Dive Under Tier 0 Concept 3)
description: 'Why → lab manual, not reference. Same loop as the rest of the curriculum: predict → run → explain the gap. Each concept: Idea → Mechanism → Lab (verified output) → Verify → Misconc.'
tags:
- tqr
- coding
- python
- fundamentals
status: stable
generated:
  by: process:tqr-import-pipeline
  at: '2026-11-14T21:20:00Z'
verified:
- by: human:maintainer
  at: '2026-11-14T21:20:00Z'
stale_after: '2027-05-14'
ccm_layer: L3
tqr_version: 2026.11.13
---

# Tier 0.1 — ELF, Linkers & Loaders (Deep-Dive Under Tier 0 Concept 3)

> Priority: **P0/P1** · Time: **~14h** · Prereqs: **Tier 0** (esp. Concept 3 — Compilers/linkers) · Iceberg: **the most durable, most AI-resistant layer of all.** The ELF format and the linker's contract have not changed in decades; an AI can emit a `build.sh`, but only someone who can read `readelf`/`nm`/`objdump` output can say *why* a binary won't load on the target.
>
> **Objective:** open the "black box" between source and a running process. After this you can read any ELF file by hand, trace the four compilation stages, explain symbol resolution + relocation, follow the dynamic linker through the PLT/GOT, and reason about **symbol versioning** — the mechanism behind every `GLIBC_2.34 not found` bug.
>
> **Mnemonic:** *Every Header Says Load Reliably, Verified* → **E**LF format · **H**eader · **S**ections vs segments · **L**inker (resolve + relocate) · **R**untime dynamic linker (PLT/GOT) · **V**ersioning.
>
> **Where this sits.** Tier 0 Concept 3 gave you the *rules* (`ldd`, static vs dynamic, the glibc floor). This companion shows the *mechanism* those rules describe, and it feeds directly into **Tier 2 Concept 3** (ABI & binary compatibility) — symbol versioning here *is* the ABI floor there.

---

## How to use this file (read once)

**Why → lab manual, not reference.** Same loop as the rest of the curriculum: **predict → run → explain the gap.** Each concept: **Idea → Mechanism → Lab (verified output) → Verify → Misconception↔Correct → Packaging hook → Hook.**

**Environment note on verified outputs.** The ELF-inspection labs (Concepts 1–6) were captured on a real run — **Linux, gcc 11.4, binutils 2.38, on AArch64**. Your box may be x86-64, so `Machine` will read `X86-64`, the interpreter will be `/lib64/ld-linux-x86-64.so.2`, and PLT opcodes differ — **the structure and the concepts are identical**; only the CPU-specific bytes change. The **ARM bare-metal + QEMU** material (Concept 7) needs `gcc-arm-none-eabi` + `qemu-system-arm`, which couldn't be installed offline here; it's presented as correct-by-construction with exact commands to run on a real toolchain.

### What an ELF file *is* (sketch it from memory before you start)

```
   ┌──────────────────────────────┐  ← e_ident magic: 7f 45 4c 46 (.ELF)
   │  ELF HEADER (Elf64_Ehdr)     │    class, endianness, type, machine, e_entry,
   │                              │    e_phoff → program headers, e_shoff → section headers
   ├──────────────────────────────┤
   │  PROGRAM HEADER TABLE        │  ← the LOADER's view: PT_LOAD segments, PT_INTERP …
   │  (segments: how to map RAM)  │
   ├──────────────────────────────┤
   │  .text  .rodata  .data  .bss │  ← the actual code & data
   │  .symtab .dynsym .interp …   │
   ├──────────────────────────────┤
   │  SECTION HEADER TABLE        │  ← the LINKER's view: where each section lives
   │  (sections: how to link)     │
   └──────────────────────────────┘
   Two tables, two audiences: sections for the linker (link time),
   segments for the loader (run time). Same bytes, two indexes.
```

ELF = **Executable and Linkable Format**. One format serves five roles: **executables** (linker output run by `exec`), **shared libraries** (`.so`, linked at runtime), **relocatable object code** (`.o`, linker input), **core dumps** (post-crash images), and **kernel modules** (`.ko`). It is byte-order- and word-size-agnostic (big/little endian, 32/64-bit) and supports dynamic linking and position-independent code. (macOS uses **Mach-O**; Windows uses **PE** — same ideas, different container.)

### Why this tier matters (the payoff)

Every "impossible" load-time failure in your packaging work lives here: a missing `.so`, a too-new `GLIBC_2.34` symbol, a wrong `RPATH`, a `libstdc++` `CXXABI` bump. People who can't read ELF *bisect blindly*; you'll run `readelf -d`, `objdump -T`, and `nm -D` and read the answer off the file. This is the single most transferable, least-rotting skill in the whole curriculum — and it's exactly what an AI can't do for you, because it requires inspecting *this* artifact against *that* target.

---

## Concept 1 — The compilation pipeline (source → ELF)

**Idea.** `gcc hello.c -o hello` hides **four** stages: **preprocess → compile → assemble → link**. Each produces a concrete, inspectable file; the last one (link) is where the `.o` becomes an ELF executable and where most build failures live.

**Mechanism.**

1. **Preprocess** (`cpp` / `gcc -E`): expands `#include`, `#define`, `#ifdef` → a single translation unit of pure C (`.i`). Header text is now inlined — this is why one `#include` can add hundreds of lines.
2. **Compile** (`cc1` / `gcc -S`): C → **assembly** (`.s`), human-readable CPU instructions. Still text.
3. **Assemble** (`as` / `gcc -c`): assembly → **object code** (`.o`), an ELF *relocatable* file with machine code plus a symbol table full of *unresolved* references.
4. **Link** (`ld`, invoked by `gcc`): combines `.o` files + startup objects (`crt1.o`, `crti.o`, `crtn.o`) + libraries → the final ELF executable, resolving symbols and relocating addresses.

### Lab 1 — Watch the four stages (verified, AArch64)

```bash
# conda-helpers/labs/tier0_1/pipeline.sh
gcc -E hello.c -o hello.i     # 1. preprocess
gcc -S hello.c -o hello.s     # 2. compile  -> assembly text
as   hello.s -o hello.o       # 3. assemble -> ELF relocatable
gcc  hello.c -o hello         # 4. link     -> ELF executable
file hello.i hello.s hello.o hello
```

**Verified output:**

```
preprocess -> 748 lines            # from ~6 lines of source, after #include <stdio.h>
compile    -> hello.s (assembler source, ASCII text)
assemble   -> ELF 64-bit LSB relocatable, ARM aarch64
link       -> ELF 64-bit LSB pie executable, ARM aarch64
```

Six lines of C became 748 after preprocessing (all of `stdio.h`), then assembly text, then an ELF **relocatable**, then an ELF **executable**. The `.o` and the executable are *both* ELF — but different `e_type` (next concept).

**Verify → disassemble the object.** `objdump -d hello.o` shows the machine code + assembly of your functions with *unresolved* call targets (offset 0, to be patched by the linker). That "call to nowhere yet" is the IOU from Tier 0 Concept 3, made visible.

**Misconception ↔ Correct.**

| Misconception | Correct |
|---|---|
| "`gcc` compiles my code." | `gcc` *drives* four tools; "compile" is only stage 2. Most failures are at stage 4 (link). |
| "The `.o` is already runnable." | It's relocatable ELF with unresolved symbols and no program headers — the loader can't run it. |
| "Preprocessing is trivial." | It inlines every header; a bad `#include` path or macro fails here, before any real compile. |

**Packaging hook.** conda's `build.sh` runs exactly this pipeline; knowing which stage a failure is in tells you where to look — a `fatal error: X.h: No such file` is stage 1/2 (missing `host` headers), an `undefined reference` is stage 4 (missing link library), a `GLIBC_ not found` is *runtime* (Concept 6).

**Hook.** *"gcc is a conductor, not a compiler: preprocess, compile, assemble, link — four players."*

---

## Concept 2 — The ELF header (the file's ID card)

**Idea.** Every ELF file opens with a fixed header (`Elf64_Ehdr`) that tells any tool how to read the rest: the **magic** (`7f 45 4c 46`), the **class** (32/64-bit), **data** (endianness), **type** (REL/EXEC/DYN/CORE), **machine** (CPU), the **entry point** (`e_entry`), and the offsets to the program- and section-header tables (`e_phoff`, `e_shoff`).

**Mechanism.**

1. **`e_ident[16]`.** Bytes 0–3 = magic `0x7f 'E' 'L' 'F'`. Byte 4 = **class** (`01`=32-bit, `02`=64-bit). Byte 5 = **data** (`01`=little-endian/LSB, `02`=big-endian/MSB). Byte 6 = version. Byte 7 = OS/ABI. The rest is padding.
2. **`e_type`.** `REL` (1, a `.o`), `EXEC` (2, a fixed-address executable), `DYN` (3, a shared object *or* a PIE — position-independent executable), `CORE` (4, a crash dump).
3. **`e_entry`.** The virtual address of the first instruction to run after loading — normally `_start` (not `main`). `e_phoff`/`e_shoff` point to the two tables (Concept 3).

### Lab 2 — Read the header and the magic (verified, AArch64)

```bash
# conda-helpers/labs/tier0_1/header.sh
xxd -l16 hello            # the first 16 bytes = e_ident
readelf -h hello         # the decoded header
```

**Verified output:**

```
00000000: 7f45 4c46 0201 0100 0000 0000 0000 0000  .ELF............
                │    │ │ │
             magic   │ │ └ version = 1
              class ─┘ └── data = little-endian (LSB)
              (02 = ELF64)

ELF Header:
  Magic:   7f 45 4c 46 02 01 01 00 ...
  Class:                             ELF64
  Data:                              2's complement, little endian
  Type:                              DYN (Position-Independent Executable file)
  Machine:                           AArch64
  Entry point address:               0x680
  Start of program headers:          64 (bytes into file)
  Start of section headers:          7296 (bytes into file)
```

The first four bytes `7f 45 4c 46` are literally `.ELF`; byte 4 `02` = 64-bit; byte 5 `01` = little-endian. `readelf -h` just decodes those bytes. Note **Type: DYN** — modern gcc builds *position-independent executables* by default (for ASLR), so an "executable" and a "shared library" share the same `e_type`.

**Verify → prove `e_entry` isn't `main`.** `readelf -h` shows the entry point (`0x680` here); `nm hello | grep _start` shows `_start`, not `main`, at that neighborhood. The OS jumps to `_start` (from `crt1.o`), which sets up the C runtime and *then* calls `main`. This is why `-nostartfiles` breaks a normal C program: you removed `_start`.

**Misconception ↔ Correct.**

| Misconception | Correct |
|---|---|
| "Execution starts at `main`." | The OS jumps to `e_entry` = `_start`; `_start` (crt1.o) sets up the runtime, then calls `main`. |
| "An executable is `EXEC` type." | Modern PIEs are `DYN` (for ASLR); `e_type` alone doesn't distinguish exe from `.so`. |
| "The file extension identifies ELF." | ELF has no mandated extension; the **magic bytes** identify it (`file` reads them). |

**Packaging hook.** `readelf -h` is your first move on any mystery binary in a build: wrong `Machine` (cross-compiled for the wrong arch — a Tier 2 build/host mistake), unexpected `Type`, or a foreign OS/ABI byte all show here instantly. `arm-none-eabi-readelf -A` additionally dumps the ABI attributes (float ABI, arch profile) that must match across linked objects.

**Hook.** *"Every ELF starts by saying `.ELF` — the header is the file telling every tool how to read it."*

---

## Concept 3 — Sections vs segments (two views of one file)

**Idea.** The same ELF bytes are indexed **twice**: the **section header table** is the **linker's** view (`.text`, `.data`, `.bss`, `.symtab`…), and the **program header table** is the **loader's** view (**segments**: `PT_LOAD`, `PT_INTERP`, `PT_DYNAMIC`…). Sections matter at *link time*; segments matter at *run time*.

**Mechanism.**

1. **Sections (link-time).** Contiguous, non-overlapping chunks with a name, type, flags, size, and file offset. `.text` = code (`SHT_PROGBITS`, executable), `.data` = initialized data, `.bss` = zero-initialized data (`SHT_NOBITS` — takes *no* file space), `.rodata` = read-only constants, `.symtab`/`.strtab` = symbols/strings, `.shstrtab` = the section *names* themselves. Section headers are **not needed to run** a program.
2. **Segments (run-time).** The loader groups sections into a few `PT_LOAD` segments with permissions (`R`/`W`/`X`) and maps them into memory. `PT_INTERP` names the dynamic linker; `PT_DYNAMIC` holds dynamic-linking metadata; `PT_NOTE` holds notes (build-id).
3. **The mapping.** One segment usually covers several sections (e.g. one read-execute `LOAD` for `.text`+`.rodata`, one read-write `LOAD` for `.data`+`.bss`). Some sections (`.symtab`, `.shstrtab`) are in *no* segment — never loaded.

### Lab 3 — Sections (linker) vs segments (loader) (verified, AArch64)

```bash
# conda-helpers/labs/tier0_1/views.sh
readelf -SW hello        # sections: the linker's view
readelf -lW hello        # segments + section->segment mapping: the loader's view
```

**Verified output (trimmed):**

```
Section Headers:                       ← LINKER view
  [13] .text    PROGBITS  ... AX       (Alloc + eXecute)
  [15] .rodata  PROGBITS  ... A
  [22] .data    PROGBITS  ... WA       (Write + Alloc)
  [23] .bss     NOBITS    ... WA       (NOBITS = zero file bytes)
  [25] .symtab  SYMTAB    ...          (no A flag -> not loaded at runtime)

Program Headers:                        ← LOADER view
  INTERP  ... [Requesting program interpreter: /lib/ld-linux-aarch64.so.1]
  LOAD    ... R E   0x10000             (.text/.rodata: read + execute)
  LOAD    ... RW    0x10000             (.data/.bss:    read + write)
  DYNAMIC ...                           (dynamic-linking metadata)
  NOTE    ...                           (build-id etc.)
```

`.bss` is `NOBITS` — the file stores only its *length*, not its (zero) bytes. The read-execute `LOAD` segment holds code; the read-write `LOAD` holds data. `.symtab` has no `A`(lloc) flag, so it's never mapped into the process — which is why you can `strip` it and still run (Concept 5).

**Verify → prove `.bss` is free on disk.** Declare a huge zero array and a huge initialized array and run `size`:

```
   text    data     bss    filename
   1506   17016   16392    sizes      # 16 KB bss array adds ~0 to the file; 16 KB data array adds 16 KB
```

**Verified:** the `.bss` array costs essentially nothing in the file (it's `NOBITS`), while the equal-sized `.data` array adds ~16 KB — the loader zero-fills `.bss` at startup. That's why "initialize to zero" is cheaper on disk than "initialize to a value."

**Misconception ↔ Correct.**

| Misconception | Correct |
|---|---|
| "Sections and segments are the same." | Sections = linker view (link time); segments = loader view (run time). One segment spans many sections. |
| "Every section is loaded into memory." | Only sections in a `PT_LOAD` segment with `A`lloc; `.symtab`/`.shstrtab` are not. |
| "`.bss` bloats my binary." | `.bss` is `NOBITS` — zero file cost; only its length is stored, zero-filled at load. |

**Packaging hook.** Section vs segment explains a lot of packaging behavior: `strip` removes link-time sections (smaller shippable binary, still runs); a bloated `.data` (vs `.bss`) inflates package size; and the `PT_INTERP` line *is* the dynamic-linker dependency conda must satisfy. `readelf -l` tells you what actually gets mapped.

**Hook.** *"Sections are for the linker, segments are for the loader — same bytes, two indexes."*

---

## Concept 4 — The linker: symbol resolution & relocation

**Idea.** The linker does two jobs when combining `.o` files: **symbol resolution** (match every *undefined* reference to a *definition*) and **relocation** (assign final addresses to everything and patch all references to point at them).

**Mechanism.**

1. **Symbol resolution.** In one file, the assembler resolves local labels itself. Across files, a call to a function defined *elsewhere* is left **undefined** (`U` in `nm`). The linker scans all inputs, finds the definition, and patches the call. An unresolved symbol at link time is the classic `undefined reference to 'foo'`.
2. **`.global` / visibility.** In assembly, labels are file-local by default; `.global name` exports them so other files can resolve against them (the C default is the opposite — externally visible unless `static`). `nm`: lowercase = local, uppercase = global; `U` = undefined, `T` = defined in text.
3. **Relocation = section merging + placement.** The linker concatenates same-named sections from each input (**merging**), then places each merged section at a base address (**placement**), and rewrites every address-bearing reference to match. A symbol at offset `0x0` in its `.o` ends up at some runtime virtual address.

### Lab 4 — Undefined until linked, then relocated (verified, AArch64)

```bash
# conda-helpers/labs/tier0_1/linker.sh   (main.c calls helper(); helper.c defines it)
gcc -c main.c -o main.o ;  gcc -c helper.c -o helper.o
nm main.o          # helper is U (undefined); main is T
nm helper.o        # helper is T (defined)
gcc main.o helper.o -o linked
nm linked | grep -E ' helper$| main$'
```

**Verified output:**

```
main.o:     U helper        0000...0000 T main      ← 'helper' unresolved here
helper.o:   0000...0000 T helper                    ← defined, at offset 0
linked:     000...072c T helper   000...0714 T main ← resolved AND relocated

relocation: helper.o offset 0x0000000000000000  ->  linked vaddr 0x00000000000072c
```

In `main.o`, `helper` is `U` (undefined). In `helper.o` it's `T` at offset `0`. After linking, it's resolved *and* its address changed from `0x0` to `0x72c` — that's **relocation**: section merging placed `helper.o`'s `.text` after `main.o`'s, and every reference was patched.

**Verify → force the two failure modes.** Link only `main.o` (`gcc main.o -o x`) → `undefined reference to 'helper'` (resolution failed). Define `helper` in *both* files → `multiple definition` (resolution ambiguous). Both errors are the linker telling you exactly which symbol it couldn't uniquely resolve — read the symbol name, not the line number.

**Misconception ↔ Correct.**

| Misconception | Correct |
|---|---|
| "`undefined reference` is a compile error." | It's a *link* error — the object compiled fine; no definition was found at link time (missing `.o`/lib). |
| "Addresses in a `.o` are final." | They're section-relative; the linker relocates them to final virtual addresses when placing sections. |
| "Everything in a `.o` is exported." | In assembly, labels are local unless `.global`; the linker only resolves against exported (global) symbols. |

**Packaging hook.** `undefined reference` in a conda build = a missing link flag (`-lfoo`) or a missing `host` library; the symbol name tells you which library provides it (`nm -D libfoo.so | grep the_symbol`). Section merging/placement is also what `RPATH` relocation (Tier 2) builds on — the linker's placement is what conda later rewrites for the install prefix.

**Hook.** *"The linker resolves the IOUs (undefined symbols) and relocates everyone to their final address."*

---

## Concept 5 — Symbols, `nm`, `strip`, and the two symbol tables

**Idea.** A **symbol** is a name for code or data (`main`, `printf`, a global). ELF has up to two symbol tables: **`.symtab`** (full, for linking/debugging, *not* loaded at runtime, strippable) and **`.dynsym`** (only what dynamic linking needs, *allocated* and loaded). `strip` removes `.symtab` to shrink the binary; the program still runs.

**Mechanism.**

1. **`.symtab` vs `.dynsym`.** `.symtab` (+ its `.strtab`) holds *every* symbol — used by the linker and the debugger. It carries **no `A`(lloc) flag**, so it isn't mapped at runtime and can be stripped. `.dynsym` (+ `.dynstr`) holds only symbols needed for **dynamic linking** (imports/exports), is `A`llocated, and stays in the running process.
2. **`nm` letters.** `T`/`t` = text (global/local), `D`/`d` = data, `B`/`b` = bss, `U` = undefined, `W` = weak. Uppercase = global (exported), lowercase = local.
3. **`strip`.** Discards `.symtab`/debug sections — smaller binary, faster to ship, but harder to debug (`gdb`/`objdump` lose names). `.dynsym` cannot be stripped (the loader needs it).

### Lab 5 — `strip` shrinks the file; it still runs (verified, AArch64)

```bash
# conda-helpers/labs/tier0_1/strip.sh
cp hello tostrip
readelf -SW tostrip | grep -cE '\.symtab|\.strtab'   # 2 tables present
ls -l tostrip
strip tostrip
readelf -SW tostrip | grep -cE '\.symtab|\.strtab'   # 0 -> removed
ls -l tostrip
./tostrip                                             # still runs
```

**Verified output:**

```
before:  2   size 9088
after :  0   size 6072       # ~33% smaller, .symtab/.strtab gone
42                            # still runs, exit 0
```

Stripping removed `.symtab`+`.strtab`, cut the file from **9088 → 6072 bytes**, and the program **still ran** — because those sections were never loaded (no `A` flag). `.dynsym` survived (the dynamic linker needs it).

**Verify → confirm what you lost and kept.** After stripping, `nm tostrip` prints `no symbols` (link/debug names gone) but `nm -D tostrip` still lists the dynamic symbols (e.g. `printf`) — proof that only `.symtab` was removed, not `.dynsym`. This is exactly why a stripped release binary gives worse backtraces but runs identically.

**Misconception ↔ Correct.**

| Misconception | Correct |
|---|---|
| "Stripping changes behavior." | It removes non-loaded link/debug info; the runtime image is unchanged (the program runs the same). |
| "`strip` removes all symbols." | It removes `.symtab`; `.dynsym` (needed to resolve imports/exports at load) stays. |
| "No symbols = can't reverse it." | Harder, not impossible; `.dynsym`, relocations, and strings remain — plan security accordingly. |

**Packaging hook.** conda packages are typically **stripped** to shrink size (debug info split into separate `-dbg` packages). Know the trade: stripped binaries need the build-id (`.note.gnu.build-id`, verified below) to match a separate debug file for symbolized crash traces. `nm -D`/`objdump -T` still work on stripped `.so`s — your ABI checks (Tier 2) don't need `.symtab`.

**Hook.** *".symtab is for you (strippable); .dynsym is for the loader (load-bearing)."*

---

## Concept 6 — Dynamic linking: `.interp`, PLT/GOT, and symbol versioning

**Idea.** A dynamically linked ELF names its **interpreter** (`.interp` → `ld-linux-*.so`), which at startup maps the shared libraries and resolves imported symbols — lazily, through the **PLT** (Procedure Linkage Table) and **GOT** (Global Offset Table). **Symbol versioning** (`printf@GLIBC_2.17`) lets one `.so` export multiple ABI-compatible versions of a symbol — and is the mechanism behind every `GLIBC_2.34 not found`.

**Mechanism.**

1. **`.interp` + startup.** For a dynamic executable, `PT_INTERP` names the dynamic linker. The kernel loads *that* first; it maps the needed `.so`s (searching `RPATH` → `LD_LIBRARY_PATH` → `RUNPATH` → `ld.so.cache` → defaults), applies relocations, then jumps to the program.
2. **PLT/GOT (lazy binding).** A call to an external function like `printf` goes through a **PLT** stub that reads a **GOT** entry. On the first call the GOT points back into the linker, which resolves `printf`'s real address and patches the GOT; subsequent calls jump straight there. This *lazy binding* avoids resolving every symbol at startup.
3. **Symbol versioning (Drepper).** A `.so` can export `foo@VER_1` and `foo@@VER_2` (the `@@` marks the *default*). Old binaries keep resolving `foo@VER_1`; new ones bind `foo@@VER_2`. This is how glibc evolves `printf`'s behavior without breaking old programs — and why a binary that needs `GLIBC_2.34` can't load against an older glibc that lacks that versioned symbol.

### Lab 6a — The interpreter, the PLT stub, and a versioned import (verified, AArch64)

```bash
# conda-helpers/labs/tier0_1/dynamic.sh
readelf -p .interp hello           # the dynamic linker path
objdump -d -j .plt hello | head    # the PLT stub for external calls
readelf -r hello | grep -i printf  # the relocation that binds printf
```

**Verified output:**

```
.interp: /lib/ld-linux-aarch64.so.1          ← the dynamic linker

.plt stub (AArch64):
  stp x16, x30, [sp,#-16]!
  adrp x16, ...        ldr x17, [x16,#...]     ← read the GOT entry
  br  x17                                       ← jump to resolved address

relocation:
  ...  R_AARCH64_JUMP_SLOT  printf@GLIBC_2.17 + 0   ← lazy-bound, VERSIONED import
```

`printf` isn't in your binary — it's a `JUMP_SLOT` relocation naming `printf@GLIBC_2.17`. The PLT stub reads the GOT; the dynamic linker fills it in on first call. The `@GLIBC_2.17` is **symbol versioning** in action.

### Lab 6b — Build a versioned shared library (verified, AArch64)

```c
// conda-helpers/labs/tier0_1/vlib.c
int compute_v1(void){ return 1; }
int compute_v2(void){ return 2; }
__asm__(".symver compute_v1,compute@LIBV_1.0");    // old, non-default
__asm__(".symver compute_v2,compute@@LIBV_2.0");   // @@ = the DEFAULT version
```

```
// vlib.map (version script)
LIBV_1.0 { global: compute; };
LIBV_2.0 { global: compute; } LIBV_1.0;   // LIBV_2.0 "inherits" 1.0
```

```bash
gcc -shared -fPIC -Wl,--version-script=vlib.map -o libv.so.1 vlib.c
readelf --dyn-syms libv.so.1 | grep compute
readelf -V libv.so.1                    # version definitions
```

**Verified output:**

```
compute@@LIBV_2.0     ← default: new links bind here
compute@LIBV_1.0      ← old binaries keep resolving this

Version definitions (.gnu.version_d):
  Name: LIBV_1.0
  Name: LIBV_2.0   Parent: LIBV_1.0
```

One library, **two ABI versions of `compute`**: existing binaries linked against `compute@LIBV_1.0` keep working; new links pick up `compute@@LIBV_2.0`. That is exactly how glibc ships an evolved `memcpy`/`printf` without breaking a decade of binaries.

**Verify → read your real glibc floor.** `objdump -T hello | grep -oE 'GLIBC_[0-9.]+' | sort -Vu | tail` prints the highest versioned symbol your binary demands (verified: `GLIBC_2.34`). **Nothing older than that can load it.** That single number is the "manylinux floor" from Tier 2 Concept 3 — now you know precisely where it comes from.

**Misconception ↔ Correct.**

| Misconception | Correct |
|---|---|
| "External calls are resolved at compile time." | They're lazy-bound at *runtime* via PLT/GOT by the dynamic linker; the binary only holds a relocation. |
| "`GLIBC_2.34 not found` is a missing library." | glibc *is* present — it just lacks that *versioned symbol*; your binary was built against a newer glibc. |
| "Bumping a `.so`'s code is always safe." | Change a symbol's ABI without versioning and old binaries break at load; symbol versioning is how you evolve safely. |

**Packaging hook.** This *is* the cross-platform bump failure: a package built against a new glibc/`libstdc++` gains a `GLIBC_2.34`/`CXXABI_1.3.13` requirement and won't load on older targets. `objdump -T` + `readelf --dyn-syms` give you the exact versioned-symbol floor before you ship — which is why conda-forge pins compilers and a `sysroot`. Symbol versioning here is the concrete mechanism under Tier 2's ABI discipline.

**Hook.** *"API is the source contract; the versioned symbol (`printf@GLIBC_2.17`) is the contract the loader enforces — miss the version and it won't load."*

---

## Concept 7 — Applied: bare-metal ARM, sections & linker scripts (offline lab)

> **Toolchain note.** This concept needs `gcc-arm-none-eabi` (`arm-none-eabi-as/ld/objcopy/nm/readelf`) + `qemu-system-arm`, which couldn't be installed offline in this write-up. The material is correct-by-construction with exact commands; run it on a box with the toolchain. It makes sections, relocation, LMA vs VMA, and C-startup *tangible* by targeting hardware with no OS.

**Idea.** On bare metal there is no loader and no OS — *you* control placement via a **linker script**, you handle the **exception vector table** at address 0, and you write the **C startup** (stack, copy `.data` from Flash to RAM, zero `.bss`) before `main` can run. This is the linker's job with the training wheels off.

**Mechanism (the pieces the material walks through).**

1. **Assemble → link → objcopy → run.** `arm-none-eabi-as add.s -o add.o` → `arm-none-eabi-ld -Ttext=0x0 -o add.elf add.o` → `arm-none-eabi-objcopy -O binary add.elf add.bin` (strip ELF wrapping down to raw bytes for Flash) → run under `qemu-system-arm -M connex -pflash flash.bin`. `nm` shows labels; changing `-Ttext` changes every label's address (relocation, live).
2. **Linker scripts = merging + placement you control.** `SECTIONS { . = 0x0; .text : { *(.text); } . = 0xA0000000; .data : { *(.data); } }` sets the location counter (`.`) and places each section. This is the explicit form of Concept 4's section placement.
3. **LMA vs VMA.** RAM is empty at power-up, so `.data` has a **load address** (LMA, in Flash, via `AT(...)`) and a **run-time address** (VMA, in RAM). Startup code copies `.data` from Flash→RAM and zeros `.bss`, then branches to `main`. The exception vectors (`reset`, `undef`, `swi`, …) sit at `0x00–0x1C` and must be placed first.
4. **C startup.** Set `sp` (r13, full-descending per AAPCS) to top of RAM, copy `.data`, zero `.bss`, then call `main` — the manual version of what `crt1.o` does for you on Linux (Concept 2).

### Lab 7 — Add two numbers on emulated ARM (commands to run on a real toolchain)

```asm
@ conda-helpers/labs/tier0_1/add.s
        .text
start:  mov r0, #5           @ r0 = 5
        mov r1, #4           @ r1 = 4
        add r2, r1, r0       @ r2 = 9
stop:   b   stop             @ infinite loop
```

```bash
arm-none-eabi-as -o add.o add.s
arm-none-eabi-ld -Ttext=0x0 -o add.elf add.o
arm-none-eabi-nm add.elf                         # start=0x0, stop=0xC (3 instrs x 4 bytes)
arm-none-eabi-objcopy -O binary add.elf add.bin  # 16 bytes: 4 instructions x 4
dd if=/dev/zero of=flash.bin bs=4096 count=4096
dd if=add.bin of=flash.bin bs=4096 conv=notrunc
qemu-system-arm -M connex -pflash flash.bin -nographic -serial /dev/null
#   (qemu) info registers   -> R02 should read 0x9
```

**Expected:** `nm` shows `start` at `0x0`, `stop` at `0xC` (each instruction is 4 bytes); the raw binary is exactly 16 bytes; QEMU's `info registers` shows **R2 = 9**. Re-link with `-Ttext=0x20000000` and every label address shifts by that base — relocation you can see.

**Verify → feel LMA vs VMA.** Extend to the C-startup example (`arm-none-eabi-gcc -nostdlib -T c-linker.lds sum.c startup.s`): `nm -n` shows `.text` in Flash from `0x0`, `.data`/`.bss` at RAM `0xA0000000+`. In QEMU, `xp /6dw 0xA0000000` shows the array copied into RAM by your startup code — proof that `.data` had two addresses and startup bridged them.

**Misconception ↔ Correct.**

| Misconception | Correct |
|---|---|
| "The linker script is optional boilerplate." | On bare metal it *is* the memory map; it decides where every section and the vectors land. |
| "`.data` lives in RAM." | Its *run-time* address (VMA) is RAM, but its *load* address (LMA) is Flash; startup copies it over. |
| "C runs straight out of reset." | No — stack, `.data` copy, and `.bss` zeroing must happen first; that's what `_start`/crt does on Linux. |

**Packaging hook.** Even if you never ship firmware, this cements the model behind hosted linking: `-Ttext`, `AT()`, LMA/VMA, and startup are the naked form of the `RPATH`, section placement, and `crt*.o` machinery conda relies on. Cross-compiling (Tier 2 build vs host) is exactly "assemble on the builder, place for the target" — the same split, made physical.

**Hook.** *"No OS, no loader — the linker script is your memory map, and startup copies the world into place."*

---

## The ELF toolbox (memorize the verbs)

| Tool | Answers | Verified example |
|---|---|---|
| `file` | What kind of ELF? | `ELF 64-bit LSB pie executable, ARM aarch64` |
| `readelf -h` | The header (class/type/machine/entry) | `Type: DYN … Machine: AArch64 … Entry 0x680` |
| `readelf -SW` | Sections (linker view) | `.text AX`, `.bss NOBITS` |
| `readelf -lW` | Segments (loader view) | `LOAD R E`, `INTERP → ld-linux…` |
| `readelf -d` | Dynamic section (`NEEDED`, `RPATH`) | shared-lib deps |
| `readelf --dyn-syms` / `-V` | Versioned dynamic symbols | `compute@@LIBV_2.0` |
| `readelf -n` | Notes (build-id, ABI-tag) | `Build ID: d8283abb…` |
| `nm` / `nm -D` | Symbols / dynamic symbols | `U helper` → `T helper` |
| `objdump -d` / `-T` | Disassembly / dynamic symtab | `printf@GLIBC_2.17` |
| `size` | text/data/bss sizes | `.bss` big, ~0 file cost |
| `strings -d` | Printable strings (data) | embedded literals |
| `strip` | Remove `.symtab` | 9088 → 6072 bytes |
| `objcopy --add-section` | Embed metadata | added `.conda` section |
| `addr2line -e` | Address → source line | crash-trace symbolication |

**Bonus verified lab — embed metadata in a package binary:**

```bash
echo "packaged-by-conda" > note.txt
objcopy --add-section .conda=note.txt --set-section-flags .conda=noload,readonly hello hello_tagged
objdump -sj .conda hello_tagged     # -> "packaged-by-conda"
```

**Verified:** a new `.conda` section appears in the section table and holds your bytes — how build-ids, provenance, and custom metadata get baked into artifacts (ties to Tier 4 provenance).

---

## Deliberate-practice lab — "read one binary cold" (90 min)

**Applied Methodology #1 (Predict-Execute) + #7 (Project-Based).** Pick any binary (`/bin/ls`) and, *predicting each answer first*:

1. `readelf -h` — class, type, machine, entry. Is it PIE (`DYN`) or `EXEC`?
2. `readelf -lW` — how many `PT_LOAD` segments, and what are their R/W/X flags? Which sections map into each?
3. `readelf -d` — what does it `NEEDED` (its shared-lib deps)? Any `RPATH`/`RUNPATH`?
4. `objdump -T … | grep GLIBC_ | sort -Vu | tail` — what's its glibc floor? Which platforms can't load it?
5. `readelf -n` — its build-id.
6. `strip` a *copy* and diff `ls -l` + `nm` before/after.

**Self-check:** name the ELF magic bytes, the difference between a section and a segment, and where a `GLIBC_2.34 not found` error actually comes from.

---

## Flashcard deck (import as `Q; A`, spaced repetition)

```
ELF stands for?; Executable and Linkable Format.
ELF magic bytes?; 0x7f 'E' 'L' 'F' (7f 45 4c 46) at offset 0.
Five roles of ELF?; Executable, shared library (.so), relocatable object (.o), core dump, kernel module.
The four compilation stages?; Preprocess -> compile (asm) -> assemble (.o) -> link (executable).
e_type REL vs EXEC vs DYN?; Relocatable .o vs fixed-address exe vs shared object / PIE.
Why is a modern executable DYN not EXEC?; It's a position-independent executable (PIE) for ASLR.
Does execution start at main?; No -- at e_entry = _start (crt1.o), which sets up the runtime then calls main.
Section vs segment?; Section = linker view (link time); segment = loader view (run time).
Which sections are NOT loaded?; Those without SHF_ALLOC: .symtab, .strtab, .shstrtab (strippable).
Why does .bss cost ~0 file bytes?; It's SHT_NOBITS -- only its length is stored, zero-filled at load.
Symbol resolution vs relocation?; Match undefined refs to definitions; then assign final addresses and patch refs.
nm letters U vs T vs t?; U undefined; T global text; t local text (uppercase = global/exported).
.symtab vs .dynsym?; Full table (link/debug, not loaded, strippable) vs dynamic-linking symbols (allocated, needed at runtime).
What does strip remove?; .symtab/.strtab + debug; binary still runs (they were never loaded). .dynsym stays.
What is .interp?; The path to the dynamic linker (ld-linux-*.so) the kernel loads first.
PLT/GOT do what?; Lazy binding of external calls: PLT stub reads GOT; linker patches GOT on first call.
Symbol versioning syntax?; foo@VER (non-default) and foo@@VER (default) via .symver + version script.
Where does 'GLIBC_2.34 not found' come from?; The binary needs that VERSIONED symbol; the target's glibc lacks it (built against newer glibc).
Dynamic linker search order?; RPATH -> LD_LIBRARY_PATH -> RUNPATH -> ld.so.cache -> default dirs.
LMA vs VMA (bare metal)?; Load address (Flash) vs run-time address (RAM); startup copies .data LMA->VMA.
```

---

## Self-check questions

1. What are the ELF magic bytes, and what do bytes 4 and 5 of `e_ident` mean?
2. Why can you `strip` a binary and still run it?
3. What two jobs does the linker do, and which `nm` letter signals a still-unresolved symbol?
4. Where does a `GLIBC_2.34 not found` error actually come from — and which tool shows the floor?
5. What's the difference between a section and a segment, and who uses each?
6. On bare metal, why does `.data` have two addresses?

**Answers.**
1. `7f 45 4c 46` (`.ELF`). Byte 4 = class (`02` = 64-bit); byte 5 = data encoding (`01` = little-endian). Verified from `xxd -l16`.
2. `strip` removes `.symtab`/debug sections, which have no `A`lloc flag and are never mapped into the process — the runtime image is unchanged (verified: 9088→6072 bytes, still ran).
3. Symbol **resolution** (match undefined refs to definitions) and **relocation** (assign final addresses + patch refs); `U` in `nm` marks an undefined (unresolved) symbol.
4. The binary requires a *versioned* symbol (e.g. `printf@GLIBC_2.34`) that the target's older glibc doesn't export; `objdump -T` / `readelf --dyn-syms` show the highest `GLIBC_` version demanded (verified floor `GLIBC_2.34`).
5. A **section** is the linker's link-time unit (`.text`, `.data`, `.symtab`); a **segment** is the loader's run-time unit (`PT_LOAD` with R/W/X). One segment maps several sections; some sections map to none.
6. RAM is empty at power-up, so `.data` has a **load** address in Flash (LMA) and a **run-time** address in RAM (VMA); startup code copies it across before `main`.

---

## References (the ones you supplied, mapped to concepts)

- **[Shared Libraries: The Dynamic Linker (slides)](https://man7.org/training/download/shlib_dynlinker_slides.pdf)** — Concept 6 (interpreter, PLT/GOT, search order).
- **[Linkers and Loaders (Levine)](https://www.iecc.com/linker/)** — Concepts 4–6 (the canonical text on resolution, relocation, dynamic linking).
- **[Building and Using Shared Libraries on Linux (man7 training)](https://man7.org/training/shlib/)** — Concepts 5–6 (soname, versioning, `RPATH`, building `.so`s).
- **[ELF Symbol Versioning (Drepper)](https://www.akkadia.org/drepper/symbol-versioning)** — Concept 6 (the definitive symbol-versioning reference; the `@`/`@@` mechanism).
- **[a3f — a series on linkers/shared libraries](https://a3f.at/lists/linkers)** — Concepts 4–6 (deep blog series).
- Plus: `man 5 elf` · `/usr/include/elf.h` (the `Elf64_Ehdr`/`Elf64_Shdr`/`Elf64_Phdr` structs) · binutils docs (`readelf`, `nm`, `objdump`, `objcopy`) · `pax-utils` (`dumpelf`) · super-strip (`sstrip`).

## Connections

Sits **beneath Tier 0 Concept 3** (it's the mechanism behind `ldd`, static/dynamic, the glibc floor) and **feeds Tier 2 Concept 3** (symbol versioning here *is* the ABI compatibility floor there — `objdump -T`/`nm -D`/`auditwheel` all read the structures dissected here). The `.note`/section-embedding lab connects to **Tier 4** (build-id, provenance). Bare-metal cross-compilation is **Tier 2**'s build-vs-host split made physical.

---

- **Lesson →** The path from source to a running process is not magic — it's four stages, two ELF tables, and a dynamic linker following versioned symbols. Once you can read `readelf`/`nm`/`objdump`, every load-time failure becomes a diagnosis, not a guess. This is the least-rotting, most AI-resistant skill in the curriculum: an AI can't inspect *your* artifact against *the target's* glibc for you.
- **For future →** Make `readelf -h`, `readelf -d`, and `objdump -T | grep GLIBC_` your reflex on any binary that "works here but not there" — read the interpreter, the `NEEDED` libs, and the versioned-symbol floor *before* touching the recipe.
- **Automate it →** `conda-helpers/verify/elf_report.py` — for a built artifact, emit one report: header (class/type/machine/entry), `NEEDED` libraries + `RPATH`, the `GLIBC_`/`CXXABI_` floor from `objdump -T`, the build-id, and stripped-or-not — the whole "read one binary cold" lab as a single CI check. It subsumes Tier 2's `abi_floor.py`.
- **Watch out for →** confusing a *link* error (`undefined reference`, missing `.o`/lib) with a *load* error (`GLIBC_ not found`, versioned-symbol floor); assuming a stripped binary changed behavior; and forgetting that `.dynsym` (not `.symtab`) is what the loader needs.
- **Post-mortem →** For each load-time failure, record the exact `readelf`/`objdump` line that named the cause (the missing `NEEDED`, the too-new versioned symbol, the wrong `Machine`). That log becomes a pattern library that turns the next failure into a 30-second lookup.

**Docs →** Store this as `conda-helpers/docs/learning/python-swe/01-1-tier0-1-fundamentals.md` (the deep-dive companion to `01-tier0-fundamentals.md`, referenced from Tier 0 Concept 3 and Tier 2 Concept 3). Runnable ELF labs in `conda-helpers/labs/tier0_1/` (`pipeline.sh`, `header.sh`, `views.sh`, `linker.sh`, `strip.sh`, `dynamic.sh`, `vlib.c`+`vlib.map`, plus the ARM `add.s` gated behind the `arm-none-eabi` toolchain).

**Utility improvement →** Build `conda-helpers/verify/elf_report.py` (Concepts 2–6, highest leverage): given a path, shell out to `readelf`/`objdump`/`nm` and print a single normalized report — ELF class/type/machine/entry, `NEEDED` + `RPATH`/`RUNPATH`, the max `GLIBC_`/`CXXABI_` versioned-symbol floor, the build-id, and whether `.symtab` is present (stripped?). Add a `--target-baseline glibc=2.28` flag that fails when the floor exceeds it. This is the "read one binary cold" deliberate-practice lab turned into a reusable pre-merge gate, and it supersedes Tier 2's `abi_floor.py` by covering the whole header + dynamic picture.

Return to `00-master-index.md`, or continue to `02-tier1-deep-python.md`.
