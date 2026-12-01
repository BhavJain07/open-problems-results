# Maximal correlation of conditionally i.i.d. shared-randomness protocols, and why hiding survives

## Setting
`X` is uniform on a finite family, with coordinates `1..n`. At coordinate `j`:
- draw a fresh shared `U_j`;
- given the prefix, let `x_j = x_j(X_{<j})` be the native probability that `X_j = 0`;
- each sample sets its bit to 0 with probability `Q_{U_j}(x_j)`, using independent local noise, where `E_U Q_U(x) = x`.

Write `V_i = (U_1..U_{i-1})`. Given `V_i`, the prefixes `X_{<i}` and `Y_{<i}` are i.i.d., and each sample has the law of `X`.

Put `λ := sup_{0<x<1} Var_U(Q_U(x)) / (x(1−x))`.
- Example 4 (`Q = x + a(x)(1{U≤x} − x)`): `λ = sup a²`.
- Example 5 (`Q = x ± f(x)`): `λ = sup f²/(x(1−x))`, which is `ℓ²/4` for `f = ℓx(1−x)`.

## Lemma
For every `f` with `E f(X_{<i})² < ∞`:
`E[f(X_{<i}) f(Y_{<i})] ≤ (E f)² + λ Var f`.

**Proof.**
1. Conditional independence gives `E[f(X)f(Y)] = E[(E[f(X)|V])²]`. Write `Var(E[f|V]) = E[(E[f|V])²] − (Ef)²`.
2. Decompose `f − Ef = Σ_{j<i} D_j`, where `D_j = E[f|X_{≤j}] − E[f|X_{<j}]`. Here `D_j = c_j(X_{<j})·(1{X_j=0} − x_j)` and `E D_j² = E[c_j² x_j(1−x_j)]`.
3. `E[D_j | V] = E[D_j | U_{≤j}] =: A_j`. This holds because `X_{≤j}` depends on `U` only through `U_{≤j}`.
4. Orthogonality: for `j < k`, `E[A_j A_k] = E[A_j E[D_k|U_{≤j}]]`. Moreover `E[D_k | X_{<k}, U_{<k}] = 0`, since averaging over the fresh `U_k` returns the native transition probability `x_k`. Hence `E[A_j A_k] = 0`.
5. Bound on each term: by conditional Jensen, `E A_j² ≤ E[(E[D_j | X_{<j}, U_j])²] = E[c_j² (Q_{U_j}(x_j) − x_j)²] = E[c_j² Var_U Q_U(x_j)] ≤ λ E D_j²`.
6. Summing over `j`: `Var(E[f|V]) = Σ_j E A_j² ≤ λ Σ_j E D_j² = λ Var f`. ∎

**Consequence.** The induced law `ρ` of `(S,T) = (x_i(X_{<i}), x_i(Y_{<i}))` lies in `C3(P)` and has maximal correlation at most `λ < 1`. Equivalently, `λ·diag(P) + (1−λ)P⊗P − ρ` is a positive semidefinite kernel.

## Hiding still works inside `C3 ∩ {ρ_max ≤ λ}`
Take `P = qδ_1 + αδ_0 + ηδ_y` with `q + α + η = 1`. Recall `x = 1` means surely absent and `x = 0` means surely present.

Take the components of `ρ = ∫ Q⊗Q dΛ(Q)` to be of two kinds:
- type A: supported on `{0, y}`, with total weight `a_A`;
- type B: any components that keep the `1`-mass.

Then `ρ(y, 1) = 0`, and `ρ(y, y) = η²/a_A` when the `y`-mass is spread evenly over type A. The maximal-correlation constraint, tested on `f = 1{x=1}`, only needs `q²/(1 − a_A) − q² ≤ λ q(1 − q)`. A fixed `a_A > 0` satisfies this. All other test functions see perturbations of size `O(√η)`.

So the dependent term is `O(η²)`, while the independent protocol contributes `2qηH(y)`. The criterion therefore forces `2 m w_iid ≥ 1`. Combined with the Dirac test at `q*`, this gives `c ≤ C* = 0.38288525996678…`.
