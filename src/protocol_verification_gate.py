#!/usr/bin/env python3
"""Zero-dependency reference operators repairing LLM-to-Scyther SPDL grammar, Dolev-Yao soundness, and evaluation."""
from __future__ import annotations
from dataclasses import dataclass
import math
import re
from typing import Mapping, Sequence


# ---------------------------------------------------------------------------
# 1. Repaired Typed PDL/SPDL Grammar & Def-Use Role Projection
# ---------------------------------------------------------------------------

KEY_TYPE_NAMES: frozenset[str] = frozenset({"SessionKey", "Key", "SymmetricKey", "SharedKey"})
EQUATIONAL_PRIMITIVES: frozenset[str] = frozenset({
    "diffie-hellman",
    "dh",
    "exp",
    "modexp",
    "xor",
    "bilinear-pairing",
    "pairing",
    "zkp",
})


def _extract_encryption_key_slot(enc_expr: str) -> str:
    """Extract key expression K from an SPDL ciphertext term '{t1, ..., tn}K'."""
    s = enc_expr.strip()
    if not s.startswith("{"):
        raise ValueError(f"Not an SPDL encryption term: {enc_expr}")
    depth = 0
    for idx, ch in enumerate(s):
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                key_expr = s[idx + 1 :].strip()
                if not key_expr:
                    raise ValueError(f"Empty key slot in encryption term: {enc_expr}")
                return key_expr
    raise ValueError(f"Unbalanced braces in encryption term: {enc_expr}")


def strict_peng_eq18_accepts_encryption(enc_expr: str) -> bool:
    """Exact Definition 2 Eq. (18) check: KeyTerm ::= pk(t) | sk(t) | k(t1, t2).

    Demonstrates why Peng et al.'s Eq. (18) syntactically rejects valid session-key
    encryptions such as '{Nb}Kab' (Yahalom, Fig. 2) and '{succ(Na), Nb}Kab' (Andrew, Fig. 1).
    """
    key_slot = _extract_encryption_key_slot(enc_expr)
    if re.fullmatch(r"(pk|sk)\(\s*[A-Za-z0-9_']+\s*\)", key_slot):
        return True
    if re.fullmatch(r"k\(\s*[A-Za-z0-9_']+\s*,\s*[A-Za-z0-9_']+\s*\)", key_slot):
        return True
    return False


def repaired_kinded_accepts_encryption(
    enc_expr: str,
    type_env: Mapping[str, str],
    kdf_symbols: frozenset[str] = frozenset({"kdf", "prf", "hash_key"}),
) -> bool:
    """Type-and-Effect kinded KeyTerm check repairing Definition 2 Eq. (18).

    Admits built-in key constructors pk(t), sk(t), k(t1, t2), variables v whose declared
    type in type_env belongs to KEY_TYPE_NAMES (e.g., var Kab: SessionKey), and declared
    key-derivation functions f_kdf(t1, ..., tq), while rejecting non-key variables (e.g., Nonce).
    """
    if strict_peng_eq18_accepts_encryption(enc_expr):
        return True
    key_slot = _extract_encryption_key_slot(enc_expr)
    if re.fullmatch(r"[A-Za-z_][A-Za-z0-9_']*", key_slot):
        return type_env.get(key_slot) in KEY_TYPE_NAMES
    m_fn = re.fullmatch(r"([A-Za-z_][A-Za-z0-9_']*)\((.+)\)", key_slot)
    if m_fn and m_fn.group(1) in kdf_symbols:
        return True
    return False


def _identifiers_in_message(msg: str) -> list[str]:
    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_']*", msg)
    reserved = {"pk", "sk", "k", "h", "H", "succ", "Fresh"}
    seen: list[str] = []
    for tok in tokens:
        if tok not in reserved and tok not in seen:
            seen.append(tok)
    return seen


def project_spdl_roles(
    protocol_name: str,
    roles: Sequence[str],
    creator_decls: Sequence[tuple[str, str, str]],
    steps: Sequence[tuple[int, str, str, str]],
    claims: Sequence[tuple[str, str, str, Sequence[str]]],
) -> dict[str, list[str]]:
    """Def-Use SPDL role projection repairing Eq. (6)-(7) -> Eq. (29)-(30) role erasure.

    Places `fresh x: T;` in creator role Gamma_{R0} and automatically projects `var x: T;`
    into Gamma_{Rj} for every distinct role Rj != R0 that receives or references x in message
    exchanges, while emitting canonical SPDL `send_i(Sender, Receiver, m)` and
    `recv_i(Sender, Receiver, m)` polarity (correcting p. 6's inverted prose definition).
    """
    role_set = set(roles)
    var_origin: dict[str, tuple[str, str]] = {}
    role_decls: dict[str, list[str]] = {r: [] for r in roles}
    role_events: dict[str, list[str]] = {r: [] for r in roles}
    role_claims: dict[str, list[str]] = {r: [] for r in roles}
    declared_in_role: dict[str, set[str]] = {r: set() for r in roles}

    for creator_role, var_name, var_type in creator_decls:
        if creator_role not in role_set:
            raise ValueError(f"Unknown creator role {creator_role} for {var_name}")
        var_origin[var_name] = (creator_role, var_type)
        role_decls[creator_role].append(f"fresh {var_name}: {var_type};")
        declared_in_role[creator_role].add(var_name)

    for idx, sender, receiver, msg in steps:
        for ident in _identifiers_in_message(msg):
            if ident in var_origin and ident not in declared_in_role[receiver]:
                _, vtype = var_origin[ident]
                role_decls[receiver].append(f"var {ident}: {vtype};")
                declared_in_role[receiver].add(ident)
        # Canonical SPDL polarity: both send_i and recv_i list (Sender, Receiver, Message)
        role_events[sender].append(f"send_{idx}({sender}, {receiver}, {msg});")
        role_events[receiver].append(f"recv_{idx}({sender}, {receiver}, {msg});")

    for label, claiming_role, prop, params in claims:
        if params:
            p_str = ", ".join(params)
            role_claims[claiming_role].append(f"claim_{label}({claiming_role}, {prop}, {p_str});")
        else:
            role_claims[claiming_role].append(f"claim_{label}({claiming_role}, {prop});")

    return {
        r: role_decls[r] + role_events[r] + role_claims[r]
        for r in roles
    }


# ---------------------------------------------------------------------------
# 2. Symbolic Dolev-Yao Intruder Closure & Equational Primitive Gate
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Atom:
    name: str


@dataclass(frozen=True)
class Func:
    op: str
    args: tuple["Term", ...]


@dataclass(frozen=True)
class Enc:
    plaintext: tuple["Term", ...]
    key: "Term"


Term = Atom | Func | Enc


def normalize_term(term: Term, equational_dh: bool = False) -> Term:
    """Normalize symbolic terms under free SPDL algebra or abelian Diffie-Hellman exponentiation."""
    if isinstance(term, Atom):
        return term
    if isinstance(term, Enc):
        return Enc(
            tuple(normalize_term(t, equational_dh) for t in term.plaintext),
            normalize_term(term.key, equational_dh),
        )
    norm_args = tuple(normalize_term(a, equational_dh) for a in term.args)
    if equational_dh and term.op == "exp" and len(norm_args) == 2:
        base, exponent = norm_args
        # Commutativity of nested Diffie-Hellman exponentiation: (g^x)^y == (g^y)^x
        if isinstance(base, Func) and base.op == "exp" and len(base.args) == 2:
            g_base, inner_exp = base.args
            exps = sorted([inner_exp, exponent], key=repr)
            return Func("exp", (Func("exp", (g_base, exps[0])), exps[1]))
    return Func(term.op, norm_args)


def inverse_key(key: Term) -> Term:
    """Return matching decryption key under Dolev-Yao asymmetric or symmetric key pairs."""
    if isinstance(key, Func) and key.op == "pk" and len(key.args) == 1:
        return Func("sk", key.args)
    if isinstance(key, Func) and key.op == "sk" and len(key.args) == 1:
        return Func("pk", key.args)
    return key


def dolev_yao_closure(
    initial_knowledge: Sequence[Term],
    intercepted_messages: Sequence[Term],
    public_constructors: Sequence[tuple[str, int]] = (("exp", 2), ("h", 1), ("pk", 1)),
    equational_dh: bool = False,
    max_depth: int = 3,
) -> set[Term]:
    """Compute bounded symbolic Dolev-Yao intruder knowledge closure.

    When equational_dh=False (Scyther's free algebra with `const exp: Function;`),
    exp(exp(g, n_I), a) != exp(exp(g, a), n_I). When equational_dh=True, nested DH
    exponents commute, exposing active man-in-the-middle decryption of unauthenticated DH.
    """
    known: set[Term] = {
        normalize_term(t, equational_dh)
        for t in list(initial_knowledge) + list(intercepted_messages)
    }

    def term_depth(t: Term) -> int:
        if isinstance(t, Atom):
            return 0
        if isinstance(t, Func):
            return 1 + max((term_depth(a) for a in t.args), default=0)
        return 1 + max([term_depth(t.key)] + [term_depth(p) for p in t.plaintext])

    changed = True
    while changed:
        changed = False
        snapshot = list(known)
        # Analysis (decryption) rule: if Enc(plaintext, K) in known and inv(K) in known -> add plaintext
        for item in snapshot:
            if isinstance(item, Enc):
                dec_key = normalize_term(inverse_key(item.key), equational_dh)
                if dec_key in known:
                    for pt in item.plaintext:
                        n_pt = normalize_term(pt, equational_dh)
                        if n_pt not in known:
                            known.add(n_pt)
                            changed = True
        # Synthesis (public function application up to max_depth)
        snapshot = [t for t in known if term_depth(t) < max_depth]
        for op, arity in public_constructors:
            if arity == 1:
                for a in snapshot:
                    cand = normalize_term(Func(op, (a,)), equational_dh)
                    if cand not in known:
                        known.add(cand)
                        changed = True
            elif arity == 2:
                for a in snapshot:
                    for b in snapshot:
                        if op == "exp" and isinstance(b, Func):
                            continue
                        cand = normalize_term(Func(op, (a, b)), equational_dh)
                        if term_depth(cand) <= max_depth and cand not in known:
                            known.add(cand)
                            changed = True
    return known


def allow_spdl_lowering(declared_primitives: Sequence[str]) -> tuple[bool, str]:
    """Bicameral Allow(S) gate blocking equational primitives from lowering to free SPDL functions."""
    for prim in declared_primitives:
        norm = prim.strip().lower()
        if norm in EQUATIONAL_PRIMITIVES:
            return (
                False,
                f"ROUTE_EQUATIONAL_PROVER: '{prim}' requires equational unification (Tamarin/ProVerif); "
                "lowering to uninterpreted SPDL `const f: Function;` is unsound.",
            )
    return True, "ALLOW_SPDL_REWRITE"


# ---------------------------------------------------------------------------
# 3. Pre-Compilation Distribution Control & Cross-Family Referee
# ---------------------------------------------------------------------------

def accessible_volume(probs: Sequence[float], tau: float = 0.05) -> int:
    """Strict superlevel Accessible Volume A_tau(p) = sum_i 1[p_i > tau]."""
    return sum(1 for p in probs if p > tau)


def top16_pigeonhole_exact(top16_probs: Sequence[float], tau: float = 0.16) -> tuple[int, bool]:
    """Exact Top-K Accessible Volume via the Pigeonhole Bound p_{K+1} <= 1 / (K + 1).

    For K >= 16 and tau > 1/17 (~0.0588), no unobserved token beyond rank 16 can exceed tau,
    making A_tau(p) over top-16 API logprobs mathematically exact with zero tail error.
    """
    k = len(top16_probs)
    max_unobserved = (1.0 - min(1.0, sum(top16_probs)))
    pigeonhole_cap = min(max_unobserved, 1.0 / float(k + 1))
    is_exact = tau >= pigeonhole_cap
    return sum(1 for p in top16_probs if p > tau), is_exact


def quartic_sharpness_bounds_top_k(top_k_probs: Sequence[float], vocab_size: int) -> tuple[float, float]:
    """Exact Schur-convex [lower, upper] bounds on ||p||_4 = (sum_{i=1}^N p_i^4)^(1/4) from Top-K logprobs."""
    k = len(top_k_probs)
    obs_m4 = sum(p ** 4 for p in top_k_probs)
    rem = max(0.0, 1.0 - sum(top_k_probs))
    p_k = min(top_k_probs) if top_k_probs else 1.0
    n_tail = max(1, vocab_size - k)

    # Lower bound: uniform spread of remaining mass across all n_tail unobserved tokens
    m4_lo = obs_m4 + n_tail * ((rem / n_tail) ** 4)
    # Upper bound: pack remaining mass at cap p_k into as many tail slots as possible
    if p_k <= 0.0 or rem <= 0.0:
        m4_hi = obs_m4
    else:
        full_slots = min(n_tail, int(rem // p_k))
        leftover = max(0.0, rem - full_slots * p_k)
        m4_hi = obs_m4 + full_slots * (p_k ** 4) + (leftover ** 4 if full_slots < n_tail else 0.0)
    return m4_lo ** 0.25, m4_hi ** 0.25


def psychometric_threshold(clarify_cost: float, correct_reward: float, wrong_commit_penalty: float) -> float:
    """Decision-theoretic watermark tau* = c_o / (R_c + C_m)."""
    if clarify_cost <= 0.0 or (correct_reward + wrong_commit_penalty) <= 0.0:
        raise ValueError("Costs and rewards must be positive.")
    return clarify_cost / (correct_reward + wrong_commit_penalty)


def unjustified_narrowing_flag(
    probs_prev: Sequence[float],
    probs_curr: Sequence[float],
    has_source_provenance: bool,
    tau: float = 0.05,
) -> bool:
    """Detect compliance-cascade option narrowing Delta A_tau <= -2 without source-clause provenance."""
    delta = accessible_volume(probs_curr, tau=tau) - accessible_volume(probs_prev, tau=tau)
    return (delta <= -2) and (not has_source_provenance)


def kloster_jensen_disagreement(forecasts: Sequence[Sequence[float]]) -> float:
    """Cross-family Brier variance decomposition D_K = mean(M_2) - M_2(p_bar)."""
    k_cnt = len(forecasts)
    if k_cnt == 0:
        return 0.0
    n_dim = len(forecasts[0])
    w = 1.0 / k_cnt
    p_bar = [sum(f[i] for f in forecasts) * w for i in range(n_dim)]
    m2_mean = sum(sum(p * p for p in f) for f in forecasts) * w
    m2_bar = sum(p * p for p in p_bar)
    return max(0.0, m2_mean - m2_bar)


def shapiro_divide_and_query_steps(statement_count: int) -> int:
    """Maximum interactive/oracle bisection queries ceil(log2(s)) to isolate a faulty PDL step."""
    if statement_count <= 1:
        return 1
    return math.ceil(math.log2(statement_count))


def shapiro_divide_and_query(steps: Sequence[str], oracle_prefix_ok) -> tuple[int, int]:
    """Shapiro Divide-and-Query binary search isolating the first faulty protocol step in <= ceil(log2(s)) probes."""
    lo, hi = 0, len(steps) - 1
    queries = 0
    while lo < hi:
        mid = (lo + hi) // 2
        queries += 1
        if oracle_prefix_ok(mid):
            lo = mid + 1
        else:
            hi = mid
    return lo, queries


# ---------------------------------------------------------------------------
# 4. Dual-Homomorphism Evaluation & Bidirectional Counterfactual Claim Audit
# ---------------------------------------------------------------------------

def _norm_stmt(s: str) -> str:
    s = re.sub(r"//.*$", "", s).strip()
    return re.sub(r"\s+", " ", s)


def peng_statement_em(generated_stmts: Sequence[str], reference_stmts: Sequence[str]) -> float:
    """Peng et al. p. 19 statement-level precision EM = n_correct / N_generated (zero recall penalty)."""
    if not generated_stmts:
        return 0.0
    ref_pool = [_norm_stmt(r) for r in reference_stmts]
    used = [False] * len(ref_pool)
    matched = 0
    for g in generated_stmts:
        gn = _norm_stmt(g)
        for idx, rn in enumerate(ref_pool):
            if not used[idx] and gn == rn:
                used[idx] = True
                matched += 1
                break
    return matched / float(len(generated_stmts))


def dual_homomorphism_metrics(
    generated_events: Sequence[str],
    reference_events: Sequence[str],
    generated_claims: Sequence[str],
    reference_claims: Sequence[str],
) -> dict[str, float | int | bool]:
    """Orthogonal transition-vs.-claim ratio-scale evaluation (Zuse measurement decomposition).

    Prevents missing security claims (e.g., AndrewRpc omitted Nisynch/Niagree attacks) from hiding
    behind 100% statement precision on send/recv transitions.
    """
    ev_prec = peng_statement_em(generated_events, reference_events)
    ev_rec = peng_statement_em(reference_events, generated_events)
    ev_f1 = (2 * ev_prec * ev_rec / (ev_prec + ev_rec)) if (ev_prec + ev_rec) > 0 else 0.0

    cl_prec = peng_statement_em(generated_claims, reference_claims)
    cl_rec = peng_statement_em(reference_claims, generated_claims)
    cl_f1 = (2 * cl_prec * cl_rec / (cl_prec + cl_rec)) if (cl_prec + cl_rec) > 0 else 0.0

    omitted_claims = max(0, len(reference_claims) - int(round(cl_rec * len(reference_claims))))
    return {
        "event_precision": round(ev_prec, 4),
        "event_recall": round(ev_rec, 4),
        "event_f1": round(ev_f1, 4),
        "claim_precision": round(cl_prec, 4),
        "claim_recall": round(cl_rec, 4),
        "claim_f1": round(cl_f1, 4),
        "omitted_claim_gap": omitted_claims,
        "incomplete_claims_fault": omitted_claims > 0,
    }


def counterfactual_claim_coverage(security_clause_shifts: Mapping[str, float], min_shift: float = 1e-3) -> list[str]:
    """Oracle-free reverse counterfactual coverage audit over natural-language security goal clauses.

    Any security requirement sentence d_j in N whose ablation produces |Delta V^{cite}(d_j)| < min_shift
    on the generated Claim block is flagged as unmodeled without requiring a ground-truth SPDL file.
    """
    return [clause for clause, shift in security_clause_shifts.items() if abs(shift) < min_shift]
