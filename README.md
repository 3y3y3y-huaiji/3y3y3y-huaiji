# Mingkai Su (苏铭楷)

Independent systems developer & formal verification researcher based in China.  
[ORCID](https://orcid.org/0009-0008-2312-6913) · [Blog](https://blog.sumingkai.de5.net/) · [LinkedIn](https://www.linkedin.com/in/mingkai-su-3989a2284) · [sumingkai1@outlook.com](mailto:sumingkai1@outlook.com) · [简体中文](#zh)

I build compilers, memory-safety tooling, and Lean 4 infrastructure. Code, proofs, and papers live in their own repositories; this page only links to them.

## Projects

### [fermix-lang](https://github.com/fermix-lang) — Systems Language & OS

[![fermix latest release](https://img.shields.io/github/v/release/fermix-lang/fermix?include_prereleases&label=fermix)](https://github.com/fermix-lang/fermix/releases)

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

<a id="merged-upstream-prs"></a>
## Merged Upstream PRs

<!-- START:MERGED_PRS -->
| PR | Status | Summary |
| --- | --- | --- |
| [ibireme/yyjson#339](https://github.com/ibireme/yyjson/pull/339) | Merged | Fix incremental read skipping past end on split UTF-8 when YYJSON_DISABLE_UTF8_VALIDATION is enabled |
| [ludocode/mpack#132](https://github.com/ludocode/mpack/pull/132) | Merged | Fix mpack_expect_str_match() on non-ASCII strings with signed char |
| [leanprover-community/mathlib4#44798](https://github.com/leanprover-community/mathlib4/pull/44798) | Merged (Bors) | style(Order/Heyting): rename inf_himp to inf_himp_self |
| [leanprover-community/mathlib4#44634](https://github.com/leanprover-community/mathlib4/pull/44634) | Merged (Bors) | refactor(RingTheory/Ideal): deprecate Ideal.mul_eq_inf_of_coprime |
<!-- END:MERGED_PRS -->

<a id="zh"></a>
<details>
<summary><strong>简体中文</strong></summary>

常驻中国的独立系统开发者与形式化验证研究者，主要做编译器、内存安全工具和 Lean 4 基础设施。代码、证明与论文都留在各自仓库里，本页只作索引。

### 项目

- **[fermix-lang](https://github.com/fermix-lang)**：[fermix](https://github.com/fermix-lang/fermix)（带显式能力权限、编译到 C 的内存安全系统语言）、[fermix-formal](https://github.com/fermix-lang/fermix-formal)（Lean 4 规格与证明）、[fermix-os](https://github.com/fermix-lang/fermix-os)（裸机 `x86_64` 能力微内核）、[fermix-wheels](https://github.com/fermix-lang/fermix-wheels)（纯 Fermix 基础库）。
- **[Qedium](https://github.com/Qedium)**：[lean-init-ide](https://github.com/Qedium/lean-init-ide)（基于 WebAssembly 的零安装浏览器版 Lean 4 IDE，[演示](https://criticalthinking.de5.net/) · [DOI](https://doi.org/10.5281/zenodo.25445877)）、[lean4-wasm](https://github.com/Qedium/lean4-wasm)（Lean 4 的 Wasm 构建与运行时）、[lean-techcore](https://github.com/Qedium/lean-techcore)（经 `nanoda` 核验的纯 `Init` 核心库）。
- **研究**：[aixiv-research](https://github.com/androidpoeple-research-bot/aixiv-research)（论文归档、DOI 目录与核验脚本）、[mahler32](https://github.com/3y3y3y-huaiji/mahler32)（Mahler 3/2 递归研究记录，[DOI](https://doi.org/10.5281/zenodo.24491264)）。

### 上游已合并 PR

见上方 [Merged Upstream PRs](#merged-upstream-prs)（仅此区块由 Actions 自动同步，其余正文可直接手改）。

</details>
