<!-- AUTO-GENERATED FILE — DO NOT EDIT DIRECTLY. -->
<!-- Source: data/profile.toml + data/aixiv_cache.json + data/github_cache.json -->
<!-- Regenerate with: uv run python scripts/profile_manager.py render -->

# 苏铭楷（MingKai Su · 安卓人）

[ORCID: 0009-0008-2312-6913](https://orcid.org/0009-0008-2312-6913) · [博客](https://blog.sumingkai.de5.net/) · [sumingkai1@outlook.com](mailto:sumingkai1@outlook.com) · [论文 DOI 目录](#doi-catalog) · [English](#english)

主要做 Lean 4 形式化工具链、Fermix 系统语言与内核实验，以及带 DOI 归档的自动化研究记录。代码、证明与审阅记录分散在各自仓库，本页只作索引。

## 主要项目

### [Qedium](https://github.com/Qedium) — Lean 4 工具链

- [lean-init-ide](https://github.com/Qedium/lean-init-ide)：浏览器端 Lean 4 环境，含 Web Worker LSP 与按需加载 Mathlib 4（[演示](https://criticalthinking.de5.net/) · [备用](https://lean-init-ide.pages.dev) · [DOI](https://doi.org/10.5281/zenodo.25445877)）。
- [lean4-wasm](https://github.com/Qedium/lean4-wasm)：Lean 4 的 WebAssembly 构建与运行时。
- [lean-techcore](https://github.com/Qedium/lean-techcore)：经 `nanoda` 核验的纯 `Init` 核心库[^1]。

### [fermix-lang](https://github.com/fermix-lang) — 语言与运行时

- [fermix](https://github.com/fermix-lang/fermix)：当前发行标签 `v1.0.0-beta.3`，采用 `"FMX1"` ABI（[DOI](https://doi.org/10.5281/zenodo.25446058)）。
- [fermix-formal](https://github.com/fermix-lang/fermix-formal)：与语言实现对应的 Lean 4 形式化规格与证明。
- [fermix-wheels](https://github.com/fermix-lang/fermix-wheels)：纯 Fermix 编写的系统基建轮子库。
- [fermix-os](https://github.com/fermix-lang/fermix-os)：基于 Fermix 的裸机 `x86_64` 操作系统内核实验。

### 研究归档与独立项目

- [aixiv-research](https://github.com/androidpoeple-research-bot/aixiv-research)：论文归档、自动化核验脚本与许可证形式化记录（当前归档 28 篇，其中 14 篇含 Zenodo DOI；[方法论 DOI](https://doi.org/10.5281/zenodo.25470295) · [许可证 DOI](https://doi.org/10.5281/zenodo.25470287)）[^3]。
- [mahler32](https://github.com/3y3y3y-huaiji/mahler32)：独立研究仓库（`aiXiv:2611.03037` · [DOI](https://doi.org/10.5281/zenodo.24491264)）。

## 已合并的上游 PR

仅收录经过核验并确认合并的外部仓库 PR[^2]。

| PR | 状态 | 改动摘要 |
| --- | --- | --- |
| [leanprover-community/mathlib4#44798](https://github.com/leanprover-community/mathlib4/pull/44798) | Merged (Bors) | style(Order/Heyting): rename inf_himp to inf_himp_self |
| [leanprover-community/mathlib4#44634](https://github.com/leanprover-community/mathlib4/pull/44634) | Merged (Bors) | refactor(RingTheory/Ideal): deprecate Ideal.mul_eq_inf_of_coprime |
| [ibireme/yyjson#339](https://github.com/ibireme/yyjson/pull/339) | Merged | Fix incremental read skipping past end on split UTF-8 when YYJSON_DISABLE_UTF8_VALIDATION is enabled |
| [ludocode/mpack#132](https://github.com/ludocode/mpack/pull/132) | Merged | Fix mpack_expect_str_match() on non-ASCII strings with signed char |

## 协作与治理

涉及仓库约定、文档审阅与许可边界的记录均保留在对应仓库：

- **Doc Tavern**[^4]：[规则原文（v4.1 SSOT）](https://github.com/fermix-lang/.github/blob/main/governance/doc-tavern/README.md) · [Qedium 审阅归档](https://github.com/Qedium/lean-init-ide/discussions/categories/doc-tavern-%E6%96%87%E6%A1%A3%E9%85%92%E9%A6%86) · [fermix 讨论记录](https://github.com/fermix-lang/fermix/discussions)
- **代理与许可文件**：[`aixiv-research/AGENTS.md`](https://github.com/androidpoeple-research-bot/aixiv-research/blob/main/AGENTS.md) · [`LICENSE.md`（Open Ladder）](https://github.com/androidpoeple-research-bot/aixiv-research/blob/main/LICENSE.md) · [`OpenLadderDeontic.lean`](https://github.com/androidpoeple-research-bot/aixiv-research/blob/main/docs/license/OpenLadderDeontic.lean)

本页由脚本自动渲染维护，最近同步日期：`2026-12-28`[^5]。

<a id="doi-catalog"></a>
<details>
<summary><strong>全部归档论文 / Full DOI Catalog（共 15 篇）</strong></summary>

| 论文 / Paper | 日期 / Date | DOI |
| --- | --- | --- |
| [Exact Anti-Ramsey Partition Number ar*(7) = 17](https://aixiv.online/abs/2612.09094) | 2026-12 | [`10.5281/zenodo.25565919`](https://doi.org/10.5281/zenodo.25565919) |
| [Non-Abelian Dihedral-Gram Multi-Entropy & Dicyclic Bounds](https://aixiv.online/abs/2612.09088) | 2026-12 | [`10.5281/zenodo.25580940`](https://doi.org/10.5281/zenodo.25580940) |
| [Obstructions to Half-Duplex Fooling Sets](https://aixiv.online/abs/2612.09085) | 2026-12 | [`10.5281/zenodo.25575109`](https://doi.org/10.5281/zenodo.25575109) |
| [Iterated Mycielskians and Triangle-Free Separation](https://aixiv.online/abs/2612.09082) | 2026-12 | [`10.5281/zenodo.25576843`](https://doi.org/10.5281/zenodo.25576843) |
| [Alternating Shortest Odd Cycles in Generalized Mycielskians](https://aixiv.online/abs/2612.09079) | 2026-12 | [`10.5281/zenodo.25550061`](https://doi.org/10.5281/zenodo.25550061) |
| [Minimally Non-Cyclic Carmichael Numbers (v6)](https://aixiv.online/abs/2612.07860) | 2026-12 | [`10.5281/zenodo.25579596`](https://doi.org/10.5281/zenodo.25579596) |
| [Sharp Structural Obstructions in Subexponential ECDLP Algorithms](https://aixiv.online/abs/2612.07816) | 2026-12-20 | [`10.5281/zenodo.25570882`](https://doi.org/10.5281/zenodo.25570882) |
| [Exact Maximal Energy of Multi-Prime Even-Omega Integral Circulant Graphs](https://aixiv.online/abs/2612.07499) | 2026-12 | [`10.5281/zenodo.25445831`](https://doi.org/10.5281/zenodo.25445831) |
| [Exact 2D Bounds for Triangular J1-J2-J3 Heisenberg AF](https://aixiv.online/abs/2612.07486) | 2026-12 | [`10.5281/zenodo.25445808`](https://doi.org/10.5281/zenodo.25445808) |
| [Exact Rational SOS Certificates for Pattern-Forming & Soliton Lattices (v2)](https://aixiv.online/abs/2612.03861) | 2026-12-20 | [`10.5281/zenodo.25582169`](https://doi.org/10.5281/zenodo.25582169) |
| [Formal Sum-of-Squares Certificates for Chaotic Flows](https://aixiv.online/abs/2612.03474) | 2026-12 | [`10.5281/zenodo.25568374`](https://doi.org/10.5281/zenodo.25568374) |
| [Exact Rational SOS Certificates for Frustrated Magnets](https://aixiv.online/abs/2612.03473) | 2026-12 | [`10.5281/zenodo.25692779`](https://doi.org/10.5281/zenodo.25692779) |
| [Ten New Pure Qutrit Entanglement-Assisted Quantum Codes](https://aixiv.online/abs/2612.03230) | 2026-12 | [`10.5281/zenodo.25583171`](https://doi.org/10.5281/zenodo.25583171) |
| [Sparse-Pair Dilation Spillover in the Lonely Runner Conjecture](https://aixiv.online/abs/2612.03227) | 2026-12 | [`10.5281/zenodo.25578367`](https://doi.org/10.5281/zenodo.25578367) |
| [Mahler 3/2 Recursion: Symbolic Exclusion Intervals and p-adic Obstructions](https://github.com/3y3y3y-huaiji/mahler32) | 2026-11 | [`10.5281/zenodo.24491264`](https://doi.org/10.5281/zenodo.24491264) |

</details>

<a id="english"></a>
<details>
<summary><strong>English</strong></summary>

## English

I work on Lean 4 tooling, the Fermix systems language and kernel experiments, and DOI-archived research notes. Code, proofs, and review logs stay in their respective repositories; this page only indexes them.

### [Qedium](https://github.com/Qedium) — Lean 4 Tooling

- [lean-init-ide](https://github.com/Qedium/lean-init-ide): Browser-based Lean 4 environment with Web Worker LSP and on-demand Mathlib 4 ([demo](https://criticalthinking.de5.net/) · [backup](https://lean-init-ide.pages.dev) · [DOI](https://doi.org/10.5281/zenodo.25445877)).
- [lean4-wasm](https://github.com/Qedium/lean4-wasm): WebAssembly build and runtime for Lean 4.
- [lean-techcore](https://github.com/Qedium/lean-techcore): Pure-`Init` core library checked by `nanoda`[^1].

### [fermix-lang](https://github.com/fermix-lang) — Language and Runtime

- [fermix](https://github.com/fermix-lang/fermix): Latest release `v1.0.0-beta.3`, `"FMX1"` ABI ([DOI](https://doi.org/10.5281/zenodo.25446058)).
- [fermix-formal](https://github.com/fermix-lang/fermix-formal): Lean 4 specifications and proofs tracking the implementation.
- [fermix-wheels](https://github.com/fermix-lang/fermix-wheels): Pure-Fermix systems infrastructure wheels.
- [fermix-os](https://github.com/fermix-lang/fermix-os): Bare-metal `x86_64` OS kernel experiments in Fermix.

### Research Archive and Standalone

- [aixiv-research](https://github.com/androidpoeple-research-bot/aixiv-research): Archived papers (28 entries total, 14 with Zenodo DOIs in the [shared DOI catalog](#doi-catalog)), verification scripts, and formalized license records ([methodology DOI](https://doi.org/10.5281/zenodo.25470295) · [license DOI](https://doi.org/10.5281/zenodo.25470287))[^3].
- [mahler32](https://github.com/3y3y3y-huaiji/mahler32): Standalone research repository (`aiXiv:2611.03037` · [DOI](https://doi.org/10.5281/zenodo.24491264)).

### Merged Upstream PRs

Only verified, merged external PRs are listed[^2].

| PR | Status | Summary |
| --- | --- | --- |
| [leanprover-community/mathlib4#44798](https://github.com/leanprover-community/mathlib4/pull/44798) | Merged (Bors) | style(Order/Heyting): rename inf_himp to inf_himp_self |
| [leanprover-community/mathlib4#44634](https://github.com/leanprover-community/mathlib4/pull/44634) | Merged (Bors) | refactor(RingTheory/Ideal): deprecate Ideal.mul_eq_inf_of_coprime |
| [ibireme/yyjson#339](https://github.com/ibireme/yyjson/pull/339) | Merged | Fix incremental read skipping past end on split UTF-8 when YYJSON_DISABLE_UTF8_VALIDATION is enabled |
| [ludocode/mpack#132](https://github.com/ludocode/mpack/pull/132) | Merged | Fix mpack_expect_str_match() on non-ASCII strings with signed char |

### Working Rules

Repository conventions, review logs, and license boundaries live next to the work:

- **Doc Tavern**[^4]: [SSOT (v4.1)](https://github.com/fermix-lang/.github/blob/main/governance/doc-tavern/README.md) · [Qedium archive](https://github.com/Qedium/lean-init-ide/discussions/categories/doc-tavern-%E6%96%87%E6%A1%A3%E9%85%92%E9%A6%86) · [fermix discussions](https://github.com/fermix-lang/fermix/discussions)
- **Agent & license files**: [`aixiv-research/AGENTS.md`](https://github.com/androidpoeple-research-bot/aixiv-research/blob/main/AGENTS.md) · [`LICENSE.md` (Open Ladder)](https://github.com/androidpoeple-research-bot/aixiv-research/blob/main/LICENSE.md) · [`OpenLadderDeontic.lean`](https://github.com/androidpoeple-research-bot/aixiv-research/blob/main/docs/license/OpenLadderDeontic.lean)

Generated from repository data; last synced `2026-12-28`[^5].

</details>

[^1]: `lean-techcore` 仅依赖 Lean 4 的 `Init`，不依赖 Mathlib，并通过独立检查器 `nanoda` 核验。
[^2]: `mathlib4` 使用 Bors 合并队列，GitHub API 的 `merged_at` 可能为空；同步脚本仅在 `merged_at != null`，或白名单仓库存在 `mathlib-bors[bot]` 合并确认记录时才收录。
[^3]: `LicenseRef-Open-Ladder-2026-12-26` 为源码可见（Source-Available）许可，不是 OSI 认证的开源许可证；`docs/license/OpenLadderDeontic.lean` 在 2026-12-27 快照中含 13 条定理，无代码级 `sorry`、`axiom` 或 `native_decide`。
[^4]: Doc Tavern 是用于核查文档声明、代码一致性与边界条件的多角色审阅流程；原文与历史讨论均放在对应组织仓库中。
[^5]: 页面内容由 `data/`、`templates/README.md.j2` 与 `scripts/profile_manager.py` 生成；`fermix` 发行标签、论文目录与上游 PR 状态通过定时任务同步，未合并 PR 不列入首页，动态字段以最近一次同步日期为准。
