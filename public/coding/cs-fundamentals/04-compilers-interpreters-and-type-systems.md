---
type: Reference
title: Compilers, Interpreters, VMs & Type Systems
description: Lexing, Pratt and PEG parsers, AST vs CST, SSA IR, bytecode VMs, lexical closures/upvalues, register allocation, Hindley-Milner, ADTs, GC, monomorphization vs vtables, and sanitizers.
tags: [cs, compilers, interpreters, parsers, ssa, type-systems, gc, vm]
status: stable
generated: { by: "agent:antigravity", at: "2026-11-28T21:00:00Z" }
verified:
  - { by: "human:maintainer", at: "2026-11-28T21:00:00Z" }
stale_after: "2027-05-28"
ccm_layer: L2
tqr_version: "2026.11.28"
---

# 04. Compilers, Interpreters & Type Systems

Hand-rolled regex splitters break on nested quotes; naive recursive-descent expression parsers explode into 15 precedence functions; and tree-walking interpreters spend 90% of CPU time chasing AST pointers.

---

## 1. Lexing, Pratt Parsing & PEG

* **Lexing:** Single-pass scanner emitting `(kind, span_start, span_len)` slices into the source buffer—zero per-token heap allocation.
* **Pratt Parsing (Top-Down Operator Precedence):** Handles arbitrary infix/prefix/postfix precedence and right/left associativity in ~40 lines using binding power (`bp`).

```python
# Runnable Pratt expression parser (handles +, *, ^ right-assoc, parentheses)
class ExprParser:
    BP = {"+": (10, 11), "-": (10, 11), "*": (20, 21), "^": (31, 30)}  # (left_bp, right_bp)

    def __init__(self, tokens: list[str]) -> None:
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> str:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else ""

    def parse(self, min_bp: int = 0) -> int:
        tok = self.tokens[self.pos]; self.pos += 1
        if tok == "(":
            lhs = self.parse(0)
            self.pos += 1  # consume ')'
        else:
            lhs = int(tok)
        while (op := self.peek()) in self.BP:
            l_bp, r_bp = self.BP[op]
            if l_bp < min_bp:
                break
            self.pos += 1
            rhs = self.parse(r_bp)
            lhs = lhs + rhs if op == "+" else lhs - rhs if op == "-" else lhs * rhs if op == "*" else lhs ** rhs
        return lhs
```

* **PEG (Parsing Expression Grammars):** Deterministic ordered choice (`/`), zero ambiguity, linear time with Packrat memoization—at the cost of $O(N \cdot G)$ memo table memory.
* **When NOT to Use Pratt/PEG:** When building an IDE formatter/linter that needs error-recovery on broken syntax across full files (use a resilient recursive-descent **CST** parser like Tree-sitter or `rowan`).

---

## 2. AST vs CST (Concrete Syntax Tree)

| Tree | Preserves Whitespace/Comments | Best For |
| :--- | :--- | :--- |
| **AST** | No (abstracts away punctuation) | Type checking, IR lowering, optimization |
| **CST** | Yes (exact lossless source fidelity) | Formatters, refactoring tools, LSP servers |

---

## 3. SSA IR (Static Single Assignment)

Every variable in SSA is assigned **exactly once**, making def-use chains explicit and enabling $O(N)$ constant propagation, dead-code elimination, and GVN. At control-flow joins, $\phi$ (phi) nodes merge versions (`x3 = phi(x1, x2)`), or Cranelift/MLIR-style **block parameters** pass values explicitly.

---

## 4. Bytecode VMs & Lexical Closures (Upvalues)

* **Stack VM (JVM, CPython) vs Register VM (Lua 5+, Dalvik):** Stack VMs emit compact 1-byte opcodes but execute more instructions (`LOAD`, `LOAD`, `ADD`). Register VMs encode operand slots in 32-bit instructions, cutting dispatch overhead by ~25–40%.
* **Closures & Upvalues:** When an inner function captures a local variable from an enclosing stack frame, it holds an **upvalue** pointing to the stack slot. When the enclosing frame returns, the VM **closes** the upvalue by moving the value from the stack into a heap-allocated cell so surviving closures still share mutations.

---

## 5. Register Allocation

* **Graph Coloring (Chaitin-Briggs):** Models live ranges as an interference graph and colors with $K$ physical registers; spills to stack when degree $\ge K$. High quality, $O(N^2)$ worst case.
* **Linear Scan:** Sorts live intervals by start position and greedily assigns registers in $O(N \log N)$. Used by JITs (V8, HotSpot C1, Cranelift) where compile speed matters.

---

## 6. Hindley-Milner Type Inference & Variance

Hindley-Milner (HM) infers principal types without annotations via **unification** + **let-polymorphism** (generalizing type variables at `let` bindings).
* **Variance:**
  * **Covariant (`+T`):** Preserves subtyping (`Cat <: Animal` $\implies$ `ReadOnlyList<Cat> <: ReadOnlyList<Animal>`). Safe for outputs/return positions.
  * **Contravariant (`-T`):** Reverses subtyping (`Handler<Animal> <: Handler<Cat>`). Safe for inputs/argument positions.
  * **Invariant:** Mutable containers (`List<T>`) MUST be invariant; covariant mutable arrays allow heap pollution at runtime.

---

## 7. Algebraic Data Types (ADTs)

Sum types (`enum Result<T, E> { Ok(T), Err(E) }`) + product types (`struct`) model exact state machines, making illegal states unrepresentable and enabling compiler-checked **exhaustiveness** on pattern matches.

---

## 8. Garbage Collection Strategies

| Strategy | Pause Behavior | Throughput | Weakness |
| :--- | :--- | :--- | :--- |
| **Tracing Mark-Sweep / Copying** | Stop-the-world (or concurrent tricolor) | High | Needs 2x–3x memory headroom for low pause |
| **Generational** | Short minor GCs on young gen | Very high | Write-barrier overhead on old $\to$ young pointers |
| **Reference Counting (RC)** | Deterministic destruction | Lower (atomic inc/dec) | Cannot free reference cycles without cycle detector |

* **When NOT to Use Tracing GC:** Hard real-time audio/avionics or tight memory-constrained embedded systems where unpredictable pauses or 2x heap overhead are fatal.

---

## 9. Monomorphization vs Vtables

* **Monomorphization (C++ templates, Rust generics):** Generates specialized machine code per concrete type. Zero indirect call overhead, enables inlining, but increases binary size and compile time.
* **Vtables (C++ `virtual`, Rust `dyn Trait`, Go interfaces):** Single compiled function taking a `(data_ptr, vtable_ptr)` fat pointer. Small binary, supports heterogeneous collections, but blocks inlining across the indirect call.

---

## 10. Compiler Sanitizers

Compile with `-fsanitize=address,undefined` during testing and fuzzing (libFuzzer/AFL++):
* **ASan:** Shadow memory detects heap/stack/global OOB and use-after-free (~2x slowdown).
* **UBSan:** Instruments signed overflow, misaligned loads, null derefs, invalid shifts (~1.2x slowdown).
* **TSan:** Tracks vector clocks on memory accesses to catch data races (~5–15x slowdown).
* **MSan:** Detects reads of uninitialized memory (requires instrumented libc++).
