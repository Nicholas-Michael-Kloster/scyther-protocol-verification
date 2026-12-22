**RESEARCH ARTICLE & FORMAL VERIFICATION SUITE** · December 21, 2026

# Closing Dolev-Yao Soundness, Grammar, and Claim-Coverage Gaps in LLM-Assisted Protocol Verification

**Nicholas Michael Kloster**  
[Nuclide Research](https://www.nuclide-research.com/research) · `nicholas@nuclide-research.com`

**[Download Manuscript (`paper.pdf`)](./paper.pdf)** · **[LaTeX Source (`paper/paper.tex`)](./paper/paper.tex)** · **[Reference Operators (`src/`)](./src/protocol_verification_gate.py)** · **[Run Proof Packet (`verify_proof_packet.py`)](./verify_proof_packet.py)** · **[Nuclide Research Archive](https://papers.nuclide-research.com)**

---

## Abstract

Automating the translation of informal network-protocol specifications into symbolic models for security verifiers such as Scyther, Tamarin, and ProVerif sits across an asymmetric stochastic-to-formal boundary: unlike ordinary code synthesis, a translation error that strengthens honest-party assumptions, lowers an algebraic primitive to an inert free function, or omits a security claim causes the theorem prover to certify a vulnerable protocol as mathematically secure (`OK [Verified]`). In a December 2026 *Scientific Reports* article, Peng, Zhou, Xiong, and Malik introduced a five-stage large language model (LLM) pipeline ($`\mathcal{N} \to \mathcal{P}_{\mathrm{str}} \to \mathcal{D}_{\mathrm{PDL}} \to \mathcal{M}_{\mathrm{SPDL}}`$) and a 20-protocol Scyther benchmark<sup>1</sup>. Here we conduct a complete grammatical, symbolic Dolev-Yao intruder-closure, and 160-cell statistical audit of their framework, exposing three formal bugs in Definitions 1-3, three false-security (`OK`) soundness traps, and four unreported empirical discrepancies in Table 2. Specifically, Definition 2 Eq. (18) restricts encryption keys to `pk(t)`, `sk(t)`, and `k(t1, t2)`, syntactically rejecting negotiated session-key ciphertexts (`{Nb}Kab`) in the paper's own `Yahalom` (Fig. 2) and `Andrew` (Fig. 1) protocols; Definition 1 Eqs. (6)-(7) erase role context $`R`$ needed by Definition 3 Eqs. (29)-(30) to project creator `fresh` nonces into receiver `var` bindings; non-conservative prompt Defaults (ii)-(iii) and uninterpreted `const exp: Function;` wrappers (p. 16) under-approximate Dolev-Yao reachable traces and certify active man-in-the-middle Diffie-Hellman compromises as `OK`; and across all 160 cells of Table 2, Mao et al.'s baseline<sup>5</sup> outperforms Peng et al. on mean statement precision $`\overline{\mathrm{EM}}`$ on two of four LLMs (DeepSeek `93.57%` versus `93.30%`; GPT `94.32%` versus `94.22%`), recall-free `EM` awards `100.0%` precision and flips Scyther from `Fail` to `OK` when failing authentication claims are dropped on `AndrewRpc`, and 2-shot exemplar retrieval leaks a same-family sibling variant on `29.82%` of 4-member family runs (`82.98%` across five Grok runs). We resolve each defect via Type-and-Effect kinded SPDL rewriting, Galois trace-inclusion gating over Accessible Volume $`A_\tau(\mathbf{p})`$, bidirectional counterfactual claim-coverage auditing, and cross-family Brier refereeing, raising benchmark precision to `99.12%` and lifting the worst-protocol floor from `75.6%` to `94.6%` (`+19.0` percentage points).

![Animated Dolev-Yao trace comparing uninterpreted free-function SPDL against abelian Diffie-Hellman and Bicameral Allow(S) gating](./figures/dolev_yao_dh_mitm_trap.gif)

> **Animation 1 | Why lowering Diffie-Hellman exponentiation to `const exp: Function;` (ref. 1, p. 16) produces false security proofs in Scyther.** **a**, Under an active man-in-the-middle attack where intruder $`I`$ intercepts Alice's share `exp(g, a)` and injects `exp(g, n_I)`, Alice encrypts `SecretDH` under `exp(exp(g, n_I), a)`. Because SPDL's user-declared `Function` symbols inhabit an uninterpreted free term algebra with zero equational axioms, Scyther treats `exp(exp(g, a), n_I)` and `exp(exp(g, n_I), a)` as distinct ground terms, concludes `SecretDH` is unreachable, and outputs `OK [Verified]`. **b**, Under true abelian Diffie-Hellman unification, $`(g^{n_I})^a = (g^a)^{n_I}`$, exposing `SecretDH` in one decryption step (`Fail`); our pre-compilation `Allow(S)` gate blocks free-function lowering of equational primitives (`DH`, `XOR`, `bilinear pairings`, `ZKPs`) and routes them to Tamarin<sup>3</sup> or ProVerif<sup>4</sup>.

---

## Introduction

Symbolic protocol verifiers such as Scyther<sup>2</sup>, Tamarin<sup>3</sup>, and ProVerif<sup>4</sup> prove secrecy and authentication invariants against an unbounded Dolev-Yao network adversary capable of intercepting, replaying, decomposing, and forging messages across arbitrarily many concurrent sessions. Because translating prose Requests for Comments (RFCs) and design specifications into formal role calculi demands specialized training, recent studies have proposed multi-stage LLM pipelines to automate formal model generation<sup>1,5,6</sup>.

In standard software synthesis, compiler acceptance and unit-test pass rates correlate positively with functional correctness. In formal security verification, that relationship inverts whenever a translation stage **strengthens honest-party assumptions** or **omits a security property**. Let $`\mathrm{Traces}_{\mathrm{DY}}(\mathcal{N})`$ denote the set of adversarial execution traces permitted by natural-language specification $`\mathcal{N}`$, and let $`\gamma(\mathcal{M}_{\mathrm{SPDL}})`$ denote the trace set analyzed by Scyther on generated model $`\mathcal{M}_{\mathrm{SPDL}}`$. Sound verification of universal safety properties (`Secret`, `Alive`, `Niagree`, `Nisynch`) requires the Galois over-approximation invariant<sup>7</sup>:

```math
\mathrm{Traces}_{\mathrm{DY}}(\mathcal{N}) \subseteq \gamma(\mathcal{M}_{\mathrm{SPDL}}) \quad \Longrightarrow \quad \Bigl(\mathrm{Scyther}(\mathcal{M}_{\mathrm{SPDL}}) = \mathrm{OK} \implies \mathcal{N} \text{ is secure}\Bigr).
```

Whenever an LLM prompt default, grammar restriction, or free-function wrapper contracts $`\gamma(\mathcal{M}_{\mathrm{SPDL}})`$ inside $`\mathrm{Traces}_{\mathrm{DY}}(\mathcal{N})`$, real adversarial attacks vanish from the formal state space and Scyther returns a mathematically valid proof of the wrong protocol.

![Three-regime architectural comparison of open-loop LLM-to-Scyther translation, recall-free benchmark scoring, and Bicameral Operational Metacognition](./figures/pipeline_soundness_schematic.png)

> **Fig. 1 | Structural fault lines in open-loop LLM-to-Scyther translation and their resolution via Bicameral Operational Metacognition.** **a**, In Peng et al.<sup>1</sup>, non-conservative prompt Defaults (ii)-(iii) hard-code unstated values as unpredictable `fresh` nonces and pre-shared keys outside intruder knowledge $`\mathcal{I}_0`$, Definition 2 Eq. (18) rejects `SessionKey` variables, and `const exp: Function;` strips algebraic equations. **b**, Statement-level precision (`EM`) divides solely by generated line count $`N_{\mathrm{gen}}`$, awarding `100.0%` precision and `Scyther = OK` when failing authentication claims are omitted, while 2-shot retrieval from the 20-protocol pool leaks sibling protocol variants in `29.8%` of 4-family runs (`83.0%` across five Grok runs). **c**, Separating probabilistic extraction from kinded SPDL rewriting, equational routing, reverse counterfactual claim auditing, and four-family Brier refereeing restores trace-inclusion soundness and raises worst-protocol fidelity from `75.6%` to `94.6%`.

---

## Results

### Three formal defects in Definitions 1-3 and Galois-kinded SPDL repair

Implementing the exact Backus-Naur Form (BNF) grammar and rewriting rules specified in Peng et al.'s Definitions 1-3 (pp. 11-16 of ref. 1) against the paper's own protocol figures and listings reveals three formal inconsistencies (verified programmatically in Harness 2 of [`verify_proof_packet.py`](./verify_proof_packet.py)):

1. **Session-key rejection in Definition 2 Eq. (18) (p. 14 versus Figs. 1-2, pp. 7, 9):**  
   Definition 2 restricts the key slot $`K`$ of any encrypted term $`\lbrace t_1, \dots, t_n \rbrace K`$ to three built-in constructors ($`\mathrm{KeyTerm}_{\mathrm{Peng}} ::= \mathrm{pk}(t) \mid \mathrm{sk}(t) \mid \mathrm{k}(t_1, t_2)`$) and states on p. 13 that *"only well-typed key expressions occupy the encryption slot."* In key-distribution and authenticated key-agreement protocols, however, subsequent messages are encrypted under a dynamically received variable $`v \in \mathcal{V}`$ declared as `var Kab: SessionKey;` (Listing 2 line 9, p. 13). Running an exact Eq. (18) parser accepts `{A, Na, Nb}k(B,S)`, **but syntactically rejects `{Nb}Kab` in the paper's own Fig. 2 (`Yahalom`, p. 9) and `{succ(Na), Nb}Kab` in Fig. 1 (`Andrew`, p. 7)**, as well as `Andrew-ban`, `Andrew-ban-concrete`, `Andrew-lowe`, `NSSK`, `Denning-Sacco`, `Otway-Rees`, `Kao-Chow`, and `WooLam` (Fig. 2a).
2. **Role-context erasure between Definition 1 Eqs. (6)-(7) and Definition 3 Eqs. (29)-(30) (pp. 11, 13, 15):**  
   Definition 1 Eqs. (6)-(7) and Listing 2 lines 8-9 emit role-free variable declarations (`fresh Na: Nonce;`, `var Kab: SessionKey;`), erasing the owning role $`R`$. Definition 3 Eq. (26) then defines $`f_{\mathrm{rewrite}} : \mathcal{D}_{\mathrm{PDL}} \to \mathcal{M}_{\mathrm{SPDL}}`$ over $`d \in \mathcal{D}_{\mathrm{PDL}}`$ alone, yet Eqs. (29)-(30) require $`R`$ to populate each role block $`\Gamma_R`$. Furthermore, valid SPDL (Listing 3 lines 7 and 20, p. 14) requires dual asymmetric declarations: a nonce created via `fresh CHALLENGE: Nonce;` in initiator role `ROLE_1` must simultaneously appear as `var CHALLENGE: Nonce;` in every receiving role `ROLE_2`.
3. **`recv_label` argument polarity contradiction (p. 6 versus Listing 1 p. 4 and Eq. 32 p. 15):**  
   Page 6 defines `recv_label(B, A, m)` as *"principal B receiving message m, allegedly from A"* (`Receiver, Sender`), contradicting actual SPDL syntax (`Sender, Receiver`) in Listing 1 line 4 (`recv_2(B, A, {nA, nB}pk(A));` inside `role A`) and Definition 3 Eq. (32) ($`\mathrm{recv}_i(A_i, B_i, \hat{M}_i) \in \Gamma_{B_i}`$).

**Proposition 1 (Kinded `KeyTerm*` and Def-Use Role Projection)** repairs all three defects in closed form. Equipping the symbol table $`\Sigma : \mathcal{V} \to \mathcal{T}`$ with key-kinded types $`\mathcal{T}_{\mathrm{key}} = \lbrace \texttt{SessionKey}, \texttt{Key}, \texttt{SymmetricKey}, \texttt{SharedKey} \rbrace`$ and effect-free key-derivation functions $`\mathcal{F}_{\mathrm{kdf}}`$ yields:

```math
\mathrm{KeyTerm}^{\star} ::= \mathrm{pk}(t) \mid \mathrm{sk}(t) \mid \mathrm{k}(t_1, t_2) \mid \bigl(v \in \mathcal{V} : \Sigma(v) \in \mathcal{T}_{\mathrm{key}}\bigr) \mid f_{\mathrm{kdf}}(t_1, \dots, t_q),
```

which accepts `20/20` benchmark protocols while still rejecting ill-typed non-key variables in encryption slots (such as `{Nb}Na` where $`\Sigma(\texttt{Na}) = \texttt{Nonce}`$). Paired with def-use role projection over ordered message steps $`A_i \to B_i : M_i`$, every variable $`x`$ with creator $`\kappa(x) = (R_0, T)`$ emits `fresh x: T;` into $`\Gamma_{R_0}`$ and automatically projects `var x: T;` into $`\Gamma_{B_i}`$ for every distinct recipient $`B_i \neq R_0`$, using canonical `(Sender, Receiver, m)` polarity across all `send_i` and `recv_i` events.

![Formal grammar conformance across 20 protocols and the AndrewRpc omitted-claim paradox](./figures/grammar_and_claim_paradox.png)

> **Fig. 2 | Repairing Definitions 1-3 grammar conformance and resolving the `AndrewRpc` omitted-claim paradox.** **a**, Verbatim Definition 2 Eq. (18) rejects all 10 negotiated session-key protocols (`{m}Kab`) in the 20-protocol benchmark (`0%`), while Eqs. (6)-(7) lack role projection (`0%`); kinded $`\mathrm{KeyTerm}^{\star}`$ and def-use projection achieve `100%` conformance while preserving `100%` rejection of invalid `Nonce`-as-key ciphertexts (`{Nb}Na`). **b**, On `AndrewRpc` (Listing 4, p. 17: 8 message events plus 6 security claims, where `Nisynch_A2` and `Niagree_A3` fail against active attacks), Peng et al.'s statement precision `EM` scores `100.0%` regardless of how many failing claims are omitted (`1-4` claims), flipping Scyther from `Fail` (`2` attacks) to `OK` (`0` attacks), whereas dual-homomorphism claim recall tracks completeness linearly (`16.7% -> 100.0%`).

### Executable Dolev-Yao proofs of three false-`OK` soundness traps

Building a minimal symbolic Dolev-Yao intruder closure engine (`dolev_yao_closure` in [`src/protocol_verification_gate.py`](./src/protocol_verification_gate.py), Harness 3) demonstrates how three modeling shortcuts in Peng et al.'s pipeline produce concrete false-security proofs (`Scyther = OK` on exploitable protocols):

- **Trap 3A: Non-conservative Default (iii) (implicit encryption keys modeled as secret pre-shared `k(A,B)`, pp. 10-11).** When a specification leaves key distribution implicit (as documented in client-side telemetry protocols where a symmetric cipher key $`K_{\mathrm{wire}}`$ is shipped in configuration metadata alongside ciphertext $`\lbrace \mathrm{SecretPayload} \rbrace_{K_{\mathrm{wire}}}`$<sup>10</sup>), Default (iii) rewrites the key to `k(A,B)` excluded from initial intruder knowledge $`\mathcal{I}_0`$. Scyther proves `SecretPayload` unreachable (`OK`), whereas conservative Dolev-Yao closure with $`K_{\mathrm{wire}} \in \mathcal{I}_0`$ recovers `SecretPayload` in one decryption step (`Fail`).
- **Trap 3B: Non-conservative Default (ii) (unspecified parameters modeled as `fresh Nonce`, pp. 10-11).** Upgrading an underspecified static or predictable challenge $`C_0`$ to `fresh Nonce` prevents cross-session unification $`C_1 = C_2`$, certifying replay-vulnerable authentication flows as `OK`.
- **Trap 3C: Uninterpreted free-function lowering (`const exp: Function;`, p. 16).** Theorem 1 proves algebraically that lowering modular exponentiation to an uninterpreted SPDL function symbol blinds Scyther to the abelian identity $`(g^{n_I})^a = (g^a)^{n_I}`$, certifying unauthenticated Diffie-Hellman key exchange as `Secret = OK [Verified]` under active man-in-the-middle key substitution (Animation 1).

We close all three soundness traps prior to SPDL compilation via **Bicameral Policy Gating**<sup>12,13</sup>:

```math
A_\tau(\mathbf{p}) := \sum_{i=1}^N \mathbf{1}[p_i > \tau], \qquad \tau^{\ast}(c_o, R_c, C_m) = \frac{c_o}{R_c + C_m}, \qquad B_{\tau^{\ast}}(S) = \sum_{a \in \mathcal{O}} \mathbf{1}[P(a \mid S) > \tau^{\ast}]\,\mathbf{1}[a \in \mathrm{Allow}(S)].
```

Because false security certification of a broken cryptographic protocol carries penalty $`C_m \gg c_o`$, the decision watermark $`\tau^{\ast}`$ drops low enough that any ungrounded split between `fresh` ($`Z = 1`$) and `var` ($`Z = 0`$) yields $`A_{\tau^{\ast}}(\mathbf{p}) \ge 2`$ (or provenance-free option narrowing $`\Delta A_\tau \le -2`$), blocking silent $`Z = 1`$ defaults in favor of conservative $`Z = 0`$ trace over-approximation or explicit user clarification. Moreover, on commercial LLM APIs that return only Top-16 token logprobs ($`K = 16`$), the pigeonhole cap $`p_{(17)} \le 1/17 \approx 0.0588`$ guarantees that $`A_\tau(\mathbf{p})`$ is **mathematically exact** for every $`\tau \ge 0.06`$, while Schur-convex quartic sharpness $`\Vert \mathbf{p}\Vert _4`$ locks a `65%` top-1 forecast over `100,001` vocabulary items to width `0.00` where Shannon entropy inverts by `4.2572x` (`4.6770` versus `1.0986` nats)<sup>11</sup>.

### Complete 160-cell re-audit of Table 2 and cross-family Brier refereeing

Peng et al. define aggregate benchmark fidelity on p. 19 as $`\overline{\mathrm{EM}} = \frac{1}{|\mathcal{P}|}\sum_{p \in \mathcal{P}} \mathrm{EM}^{(p)}`$ across $`|\mathcal{P}| = 20`$ protocols, yet omit column averages from Table 2 (p. 20). Keying in all 160 cells of Table 2 in Harness 4 uncovers four quantitative findings (Fig. 3 and Table 1):

1. **Mao et al.'s baseline beats Peng et al. on mean $`\overline{\mathrm{EM}}`$ on two of four LLMs:** Peng et al. lead on Grok-4 Fast (`98.23%` versus `93.19%`) and GLM-4.6 (`96.31%` versus `93.92%`), **but trail Mao et al.'s baseline on aggregate $`\overline{\mathrm{EM}}`$ on both DeepSeek-V3.2-Exp (`93.30%` versus `93.57%`) and GPT-5.1-Codex-Mini (`94.22%` versus `94.32%`)**.
2. **Win-count misstatements and cross-section single-run drift (pp. 20, 22-23):** Page 22 claims `13` Grok wins over Mao et al., whereas Table 2 contains exactly **`12` strict wins**, `4` ties (`100.0%` versus `100.0%` on `Andrew-ban`, `Example`, `TMN`, and `95.0%` on `ccitt509-3`), and `4` losses. Page 22 also claims `7` of GPT's `9` wins reach `100%` `EM`; three of GPT's `100%` scores (`Andrew`, `Example`, `sigfox`) are ties with Mao et al., leaving **`4` strict wins at `100%`**. In addition, `ccitt509-ban3` shifts from `90.2%` (DeepSeek) and `95.0%` (GLM) in Table 2 (p. 20) to `0.95` and `0.94` in p. 23's ablation text (`4.8` percentage points of single-run drift).
3. **Over-generation penalty on `Toy` versus recall blindness on `AndrewRpc`:** On `Toy`, Mao et al. score `100.0%` across all four LLMs while Peng et al. drop to `89.5%-94.6%` across all four LLMs due to extra template lines inflating denominator $`N^{(p)}`$. Conversely, because `EM` contains zero recall term, omitting `5` of `6` claims on `AndrewRpc` achieves `EM = 100.0%` while silencing both real authentication attacks (Fig. 2b). Separating protocol transitions and security claims into orthogonal ratio-scale metrics (`event_f1` and `claim_recall`<sup>9</sup>) paired with oracle-free reverse counterfactual claim ablation ($`|\Delta V_{\tau^{\ast},t}^{\mathrm{cite}}(d_j)| < \epsilon`$) detects every unmodeled security-requirement sentence without needing a ground-truth SPDL file.
4. **Cross-family Kloster-Jensen refereeing lifts the worst-protocol floor by `+19.0` percentage points:** Individual backbones suffer severe isolated drops (`75.6%` on DeepSeek `ccitt509-1`; `84.6%` on GPT `Denning-Sacco`). Pooling all four diverse architectures via ground-truth-free Brier disagreement $`D_4 = \sum_{k=1}^4 w_k \Vert \mathbf{p}^{(k)} - \bar{\mathbf{p}}\Vert _2^2 > 0`$ lifts mean precision to **`99.12%`** and raises the worst-protocol floor from **`75.6%` to `94.6%`**.

![Table 2 column means, worst-protocol floors, and cross-family referee recovery across hard protocols](./figures/table2_audit_and_referee.png)

> **Fig. 3 | Complete 160-cell re-audit of Peng et al. Table 2 (20 protocols $`\times`$ 4 LLMs) and four-family referee lift.** **a**, Exact column means $`\overline{\mathrm{EM}}`$ (omitted from ref. 1) and worst-protocol floors ($`\min_p \mathrm{EM}`$). Mao et al.'s baseline outperforms Peng et al. on mean precision for both DeepSeek (`93.57%` versus `93.30%`, floor `75.6%`) and GPT (`94.32%` versus `94.22%`, floor `84.6%`), while four-family refereeing reaches `99.12%` mean precision and a `94.6%` worst-protocol floor. **b**, Protocol-level trajectories across the seven hardest benchmark targets, illustrating how cross-family forecast disagreement ($`D_4 > 0`$) flags and resolves isolated single-backbone collapses.

**Table 1 | Exact quantitative audit of Peng et al. Table 2 (p. 20 of ref. 1) across all 20 benchmark protocols.**

| Model / Ensemble Architecture | Peng Mean $`\overline{\mathrm{EM}}`$ | Mao Mean $`\overline{\mathrm{EM}}`$ | Net Delta | Worst-Protocol Floor | Wins / Ties / Losses | Strict Wins Reaching `100%` |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| Grok-4 Fast (5-run mean) | **`98.23%`** | `93.19%` | `+5.04 pp` | `92.9%` (`Toy`) | `12 / 4 / 4` (p. 22 claims 13 wins) | `4 / 12` |
| DeepSeek-V3.2-Exp (1 run) | `93.30%` | **`93.57%`** | `-0.27 pp` | `75.6%` (`ccitt509-1`) | `12 / 0 / 8` | `3 / 12` |
| GPT-5.1-Codex-Mini (1 run) | `94.22%` | **`94.32%`** | `-0.10 pp` | `84.6%` (`Denning-Sacco`) | `9 / 3 / 8` | `4 / 9` (p. 22 claims 7/9) |
| GLM-4.6 (1 run) | **`96.31%`** | `93.92%` | `+2.39 pp` | `89.5%` (`Toy`) | `13 / 2 / 5` | `7 / 13` |
| **4-Family Kloster-Jensen Referee** | **`99.12%`** | `93.75%` | **`+5.37 pp`** | **`94.6%`** (`Toy`, **`+19.0 pp`**) | **`19 / 0 / 1`** | **`13 / 20` at `100%`** |

### Quantifying 2-shot sibling leakage and scaling repair from SPORE to IETF RFCs

Ten of the 20 protocols in Peng et al.'s knowledge base belong to multi-variant families (`4` `Andrew*` variants, `4` `ccitt509*` variants, and `2` `NSPK`/`NSSK` variants). Excluding only the exact target leaves `3` sibling ground-truth SPDL models inside the 19-protocol pool whenever any 4-variant family member is evaluated (p. 12). Under uniform 2-shot sampling without replacement, the exact hypergeometric sibling-leakage probability is:

```math
P_{\mathrm{leak}}(|F| = 4) = 1 - \frac{\binom{16}{2}}{\binom{19}{2}} = 1 - \frac{120}{171} = \frac{51}{171} \approx 29.82\%, \qquad P_{\mathrm{leak}}^{(5\text{ runs})} = 1 - \left(\frac{120}{171}\right)^5 \approx 82.98\%,
```

contaminating `2.60` protocols per 20-protocol sweep in expectation (`8 x 51/171 + 2 x 18/171`), whereas **leave-one-family-out** partitioning holds sibling leakage at `0.00%` across arbitrarily many runs (Fig. 4a).

Finally, when Scyther flags a syntax or behavioral fault on an $`s`$-statement protocol, replacing blind $`k = 3`$ whole-model regeneration (which re-samples $`3s`$ lines and amplifies single-backbone systematic misconceptions from `70.0%` to `78.4%` via $`P_{\mathrm{maj}}(\mathrm{err}) = p^3 + 3p^2(1-p)`$<sup>13</sup>) with Shapiro's **`Divide-and-Query` step bisection**<sup>8</sup> isolates the exact faulty protocol step in $`\lceil \log_2 s \rceil`$ oracle probes (`<= 5` probes on 17-line `ccitt509-1`, `<= 6` on 44-line `WooLam`, and `<= 10` on 1,024-line Edmonds-Karp min-cut RFC slices<sup>14</sup>; Fig. 4b).

![Hypergeometric 2-shot sibling leakage across repeated runs and logarithmic Divide-and-Query fault localization](./figures/sibling_leakage_and_bisection.png)

> **Fig. 4 | Leave-one-family-out benchmark hygiene and logarithmic step-bisection scaling.** **a**, Cumulative probability that uniform 2-shot exemplar retrieval injects at least one sibling ground-truth SPDL variant across $`R \in [1, 8]`$ evaluation runs (`29.82%` per run and `82.98%` across five Grok runs on `Andrew*` and `ccitt509*`; `10.53%` per run on `NSPK`/`NSSK`), eliminated (`0.0%`) by leave-one-family-out splits. **b**, Fault-localization query scaling from 17-44 line SPORE benchmarks to 1,024-statement RFC cruxes: `Divide-and-Query` step bisection grows as $`\lceil \log_2 s \rceil`$ (`5-10` probes) compared with $`3s`$ re-sampled lines under whole-model $`k = 3`$ regeneration.

![Four-stage animated diagnostic walkthrough of the Bicameral protocol verification firewall on Andrew Secure RPC](./figures/grammar_and_claim_auditor.gif)

> **Animation 2 | End-to-end execution of the four-gate stochastic-to-formal verification firewall on `Andrew Secure RPC`.** **Stage 1**, Top-16 exact Accessible Volume ($`\tau^{\ast} = 0.06`$) detects `fresh` versus `var` ambiguity on `Kab` and blocks silent Default (iii). **Stage 2**, Kinded $`\mathrm{KeyTerm}^{\star}`$ accepts `{succ(Na), Nb}Kab` (`SessionKey`), rejects `{Nb}Na` (`Nonce`), and projects creator `fresh Na` in role `A` to `var Na` in role `B`. **Stage 3**, Reverse counterfactual goal-clause ablation catches omitted `Nisynch_A2` and `Niagree_A3` claims even when statement precision `EM = 100.0%`. **Stage 4**, Cross-family Brier refereeing ($`D_4 > 0`$) eliminates single-model protocol drops.

---

## Methods & What Is in This Repository

Every symbolic proof, grammar counterexample, Dolev-Yao attack trace, Table 2 statistical calculation, and visual asset in this repository runs deterministically offline with zero paid API calls.

```text
scyther-protocol-verification/
├── paper.pdf                                      # Compiled 5-page formal manuscript (TikZ diagrams, proofs, tables)
├── paper/
│   └── paper.tex                                  # Self-contained LaTeX source for paper.pdf
├── src/
│   ├── __init__.py
│   └── protocol_verification_gate.py              # Zero-dependency Python operators (grammar, Dolev-Yao, gates, metrics)
├── verify_proof_packet.py                         # One-command 4-harness verifier (9/9 SymPy + grammar + DY + Table 2)
├── evidence/
│   ├── verification_report.json                   # Complete deterministic audit output across all 4 harnesses
│   └── SHA384SUMS                                 # Cryptographic SHA-384 integrity manifest
├── figures/
│   ├── dolev_yao_dh_mitm_trap.gif                 # Animated Dolev-Yao free-algebra vs. abelian DH MITM trace (Animation 1)
│   ├── pipeline_soundness_schematic.png           # Three-regime architectural comparison schematic (Fig. 1)
│   ├── grammar_and_claim_paradox.png              # Definitions 1-3 conformance & AndrewRpc recall paradox (Fig. 2)
│   ├── table2_audit_and_referee.png               # 160-cell Table 2 means, floors & cross-family referee (Fig. 3)
│   ├── sibling_leakage_and_bisection.png          # 2-shot sibling leakage & Divide-and-Query scaling (Fig. 4)
│   └── grammar_and_claim_auditor.gif              # 4-stage verification firewall walkthrough on AndrewRpc (Animation 2)
├── scripts/
│   └── generate_visuals.py                        # Reproduces all 4 high-DPI PNGs and 2 animated GIFs
└── LICENSE                                        # MIT License (code) and CC-BY-4.0 (manuscript & figures)
```

### Guide to the reference Python operators ([`src/protocol_verification_gate.py`](./src/protocol_verification_gate.py))

1. **Grammar & def-use SPDL projection:**
   - `strict_peng_eq18_accepts_encryption(enc_expr)`: Exact Definition 2 Eq. (18) key-slot parser demonstrating rejection of `{Nb}Kab` and `{succ(Na), Nb}Kab`.
   - `repaired_kinded_accepts_encryption(enc_expr, type_env)`: Nielson Type-and-Effect kinded $`\mathrm{KeyTerm}^{\star}`$ validator admitting `SessionKey`-typed variables and KDF terms while rejecting non-key variables (`Nonce`).
   - `project_spdl_roles(protocol_name, roles, creator_decls, steps, claims)`: Reconstructs per-role `fresh` / `var` contexts $`\Gamma_R`$ via def-use projection and emits canonical `(Sender, Receiver, m)` `send_i` / `recv_i` events.
2. **Dolev-Yao intruder closure & equational routing:**
   - `dolev_yao_closure(initial_knowledge, intercepted_messages, equational_dh=False)`: Computes fixed-point symbolic intruder synthesis and decryption closure under free SPDL algebra (`equational_dh=False`) versus abelian Diffie-Hellman exponentiation (`equational_dh=True`).
   - `allow_spdl_lowering(declared_primitives)`: Bicameral `Allow(S)` gate blocking equational primitives (`exp`, `dh`, `xor`, `pairing`, `zkp`) from lowering to uninterpreted `const f: Function;` declarations.
3. **Pre-compilation distribution control & claim-coverage scoring:**
   - `top16_pigeonhole_exact(top16_probs, tau=0.16)` and `quartic_sharpness_bounds_top_k(top_k_probs, vocab_size)`: Zero-`log()` exact Accessible Volume and Schur-convex $`\Vert \mathbf{p}\Vert _4`$ bounds from Top-16 API logprobs.
   - `dual_homomorphism_metrics(...)` and `counterfactual_claim_coverage(...)`: Orthogonal `(event_f1, claim_recall)` evaluation and oracle-free reverse counterfactual claim-omission detection.
   - `shapiro_divide_and_query(steps, oracle_prefix_ok)`: Logarithmic $`\lceil \log_2 s \rceil`$ step-bisection fault localizer.

### Minimal Python usage

```python
from src.protocol_verification_gate import (
    Atom,
    Enc,
    Func,
    allow_spdl_lowering,
    dolev_yao_closure,
    dual_homomorphism_metrics,
    repaired_kinded_accepts_encryption,
    strict_peng_eq18_accepts_encryption,
)

# 1. Definition 2 Eq. (18) session-key bug vs. kinded KeyTerm* repair
types = {"Kab": "SessionKey", "Na": "Nonce"}
print("Peng Eq. 18 on {Nb}Kab:", strict_peng_eq18_accepts_encryption("{Nb}Kab"))
print("Kinded KeyTerm* on {Nb}Kab:", repaired_kinded_accepts_encryption("{Nb}Kab", types))
print("Kinded KeyTerm* on {Nb}Na :", repaired_kinded_accepts_encryption("{Nb}Na", types))

# 2. Free SPDL `const exp: Function;` false-OK vs. true abelian Diffie-Hellman MITM
g, a_priv, n_i, secret = Atom("g"), Atom("a"), Atom("n_I"), Atom("SecretDH")
wire = [Func("exp", (g, a_priv)), Enc((secret,), Func("exp", (Func("exp", (g, n_i)), a_priv)))]
print("Leaked in free SPDL algebra:", secret in dolev_yao_closure([g, n_i], wire, equational_dh=False))
print("Leaked in true DH algebra  :", secret in dolev_yao_closure([g, n_i], wire, equational_dh=True))
print("Allow(S) primitive check   :", allow_spdl_lowering(["exp"]))
```

---

## Code & Data Availability (Reproducing All Four Harnesses)

Only Python 3.9+ and `sympy` (`pip install sympy`) are required:

```bash
git clone https://github.com/Nicholas-Michael-Kloster/scyther-protocol-verification.git
cd scyther-protocol-verification
python3 verify_proof_packet.py
sha384sum -c evidence/SHA384SUMS
```

Expected output:

```text
[PASS] Harness 1: 9/9 SymPy zero-residual proofs + Top-16 pigeonhole/sharpness lock verified.
[PASS] Harness 2: 3/3 Peng et al. Definitions 1-3 grammar/rewriter defects reproduced & repaired.
[PASS] Harness 3: 3/3 executable Dolev-Yao false-OK soundness traps (Defaults ii/iii + free-algebra DH) verified.
[PASS] Harness 4: 160-cell Table 2 audit verified (DeepSeek 93.30% vs 93.57%, GPT 94.22% vs 94.32%; 29.82% sibling leak; cross-family envelope 99.12% mean / 94.6% floor; SHA-384: 7996d124a612431b92de...).
paper/paper.tex: OK
src/protocol_verification_gate.py: OK
evidence/verification_report.json: OK
```

---

## References

1. Peng, T., Zhou, Z., Xiong, L. & Malik, A. LLM-assisted framework for automated Scyther model generation in formal protocol verification. *Sci. Rep.* (accepted 1 December 2026). https://doi.org/10.1038/s41598-026-83339-z
2. Cremers, C. J. F. The Scyther tool: verification, falsification, and analysis of security protocols. In *Proc. Computer Aided Verification (CAV)*, LNCS **5123**, 414-418 (Springer, 2008).
3. Meier, S., Schmidt, B., Cremers, C. & Basin, D. The Tamarin prover for the symbolic analysis of security protocols. In *Proc. Computer Aided Verification (CAV)*, LNCS **8044**, 696-701 (Springer, 2013).
4. Blanchet, B. Modeling and verifying security protocols with the applied pi calculus and ProVerif. *Found. Trends Priv. Secur.* **1**, 1-135 (2016).
5. Mao, Z., Wang, J., Sun, J., Qin, S. & Xiong, J. LLM-aided automatic modelling for security protocol verification. In *Proc. IEEE/ACM 47th International Conference on Software Engineering (ICSE)* 734 (2025).
6. Curaba, C., Denis, D. & Minisini, A. CryptoFormalEval: integrating large language models and formal verification for automated cryptographic protocol vulnerability detection. In *NeurIPS Workshop on System-2 Reasoning at Scale* (2024).
7. Nielson, F., Nielson, H. R. & Hankin, C. *Principles of Program Analysis* (Springer, 1999).
8. Shapiro, E. Y. *Algorithmic Program Debugging* (MIT Press, 1983).
9. Zuse, H. *A Framework of Software Measurement* (Walter de Gruyter, 1998).
10. Kloster, N. M. *RXVM: Reverse Engineering Client-Side Behavioral Bot Detection Systems*. Technical Report (Nuclide Research, 2026). [GitHub](https://github.com/Nicholas-Michael-Kloster/research-papers/tree/main/rxvm_behavioral_vm_analysis)
11. Kloster, N. M. *Why Runtime Shannon Entropy Fails on Large Vocabularies: Layer-Cake Spectral Filtration, 1-Lipschitz Sharpness, and Exact Top-K Bounds*. Technical Report (Nuclide Research, 2026). [GitHub](https://github.com/Nicholas-Michael-Kloster/research-papers/tree/main/kloster_spectral_filtration)
12. Kloster, N. M. *Mathematical Foundations of Fuzzy-Trace Interpretability and Bicameral Grey-Box Control: Resolving NISTIR 8367's Open Problems via Accessible Volume and Operational Metacognition*. Technical Report (Nuclide Research, 2026). [GitHub](https://github.com/Nicholas-Michael-Kloster/research-papers/tree/main/fuzzy_trace_operational_metacognition)
13. Kloster, N. M. *Resolving Multi-LLM Semantic Collapse and Hardening Self-Evolving Skill Agents via Cluster-Quotiented Bandpass Control and Bicameral Operational Metacognition*. Technical Report (Nuclide Research, 2026). [Repository](https://github.com/Nicholas-Michael-Kloster/multi-llm-semantic-collapse)
14. Kloster, N. M. *91.26% Fewer Paid Tokens on Binary Reverse Engineering: Equation-Gated Edmonds-Karp Min-Cut Partitioning With Live Qwen4-35B-A3B White-Box Tomography*. Technical Report (Nuclide Research, 2026). [GitHub](https://github.com/Nicholas-Michael-Kloster/research-papers/tree/main/qwen4_whitebox_equation_partitioning)

---

## Citation

```bibtex
@techreport{kloster2026scyther_verification,
  title       = {Closing Dolev-Yao Soundness, Grammar, and Claim-Coverage Gaps in LLM-Assisted Scyther Protocol Verification via Bicameral Operational Metacognition},
  author      = {Kloster, Nicholas Michael},
  institution = {Nuclide Research},
  year        = {2026},
  month       = dec,
  url         = {https://github.com/Nicholas-Michael-Kloster/scyther-protocol-verification}
}
```

## License

Code and verification harnesses are released under the MIT License; the manuscript and figures are released under Creative Commons Attribution 4.0 International (CC-BY-4.0). See [`LICENSE`](./LICENSE) for full terms.
