# Mingkai Su (苏铭楷)

Independent systems developer & formal verification researcher based in China.  
[ORCID](https://orcid.org/0009-0008-2312-6913) · [Blog](https://blog.sumingkai.de5.net/) · [LinkedIn](https://www.linkedin.com/in/mingkai-su-3989a2284) · [sumingkai1@outlook.com](mailto:sumingkai1@outlook.com)

I build compilers, memory-safety tooling, and Lean 4 infrastructure. Code, proofs, and papers live in their own repositories; this page only links to them.

## Projects

### [fermix-lang](https://github.com/fermix-lang) — Systems Language & OS
- [fermix](https://github.com/fermix-lang/fermix) — Memory-safe systems language compiling to C with explicit capability checks.
- [fermix-formal](https://github.com/fermix-lang/fermix-formal) — Lean 4 specifications and proofs.
- [fermix-os](https://github.com/fermix-lang/fermix-os) — Bare-metal `x86_64` capability microkernel written in Fermix.
- [fermix-wheels](https://github.com/fermix-lang/fermix-wheels) — Standard infrastructure packages in Fermix.

### [Qedium](https://github.com/Qedium) — Lean 4 Browser Tooling
- [lean-init-ide](https://github.com/Qedium/lean-init-ide) — Zero-install Lean 4 IDE in the browser via WebAssembly ([Demo](https://criticalthinking.de5.net/) · [DOI](https://doi.org/10.5281/zenodo.25445877)).
- [lean4-wasm](https://github.com/Qedium/lean4-wasm) — WebAssembly build and runtime for Lean 4.
- [lean-techcore](https://github.com/Qedium/lean-techcore) — Pure-`Init` core library verified by `nanoda`.

### Research
- [aixiv-research](https://github.com/androidpoeple-research-bot/aixiv-research) — Archived papers, DOI catalog, and verification scripts.
- [mahler32](https://github.com/3y3y3y-huaiji/mahler32) — Mahler 3/2 recursion research notes ([DOI](https://doi.org/10.5281/zenodo.24491264)).

## Merged Upstream PRs

| Repository & PR | Area | Summary |
| --- | --- | --- |
| [ibireme/yyjson#339](https://github.com/ibireme/yyjson/pull/339) | C / Safety | Fix incremental read skipping past end on split UTF-8 when validation is disabled |
| [ludocode/mpack#132](https://github.com/ludocode/mpack/pull/132) | C / Safety | Fix `mpack_expect_str_match()` on non-ASCII strings with signed `char` |
| [leanprover-community/mathlib4#44798](https://github.com/leanprover-community/mathlib4/pull/44798) | Lean 4 | `style(Order/Heyting): rename inf_himp to inf_himp_self` |
| [leanprover-community/mathlib4#44634](https://github.com/leanprover-community/mathlib4/pull/44634) | Lean 4 | `refactor(RingTheory/Ideal): deprecate Ideal.mul_eq_inf_of_coprime` |
