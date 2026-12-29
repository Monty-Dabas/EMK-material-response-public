# Signed response and passivity screen

29 December 2026. The existing v1 proxy defines reciprocity gap as |L_qe−L_eq|, and v2 uses absolute site and bond mismatches. These are **magnitudes**, not directional measurements. Indeed the v1 proxy gives identical generated matrices when electric field, temperature gradient and strain signs are simultaneously reversed; reversing lattice iteration order preserves the aggregate v2 directionality score. This behavior is pinned by regression controls, not changed or interpreted as evidence of reciprocal or nonreciprocal physics.

Transfer [entropy-gate Proposition 1 and bounded margins](https://github.com/Parveen117/Publications/blob/b881b5ceb8f60432a738e2e8864646cb80a89cb9/papers/entropy-gates/THEOREM.md) to an independent screening-only adapter. For a separately supplied real two-channel response L in common, calibrated force/flux coordinates, let S=(L+L^T)/2 and K=(L−L^T)/2. The scalar x^T L x=x^T S x since x^T K x=0; transposition preserves the quadratic response and absolute cross gap while reversing the signed gap. Thus the magnitude or scalar cost cannot determine the signed response.

## Exact bounded rule

Let each entry lie in its independent declared rational interval a,b,c,d for Lqq,Lqe,Leq,Lee. The signed cross-gap range is exactly [b_lo−c_hi, b_hi−c_lo]. Its sign is resolved if and only if zero is excluded. The symmetric off-diagonal t=(b+c)/2 lies in [(b_lo+c_lo)/2,(b_hi+c_hi)/2]. A real symmetric 2x2 matrix is PSD iff its diagonals and determinant are nonnegative; this follows by completing the square (including the zero-diagonal case). Every S in the box is PSD iff

    a_lo >= 0, d_lo >= 0, a_lo*d_lo >= max(t_lo²,t_hi²).

Necessity follows by selecting endpoints simultaneously; sufficiency follows from monotonicity of the product of nonnegative diagonals and the convex square bound. This is conditional on the full independent box in the common calibrated coordinate frame. Robust PSD false means not all matrices in the prescribed box are PSD, not necessarily that the actual response is nonpassive.

The opt-in adapter admits a signed response **within the declared finite box** only when both tests pass. The transpose controls have the same symmetric response and absolute gap but opposite signed gap. An unresolved gap and an indefinite symmetric part both withhold the signed response. Exact synthetic certificates plus the existing five material proxy and four-site lattice reversal controls are provided. No measured direction, device effect, entropy production, or validated material law is inferred. The v1–v9 public snapshot and private layer exclusions remain unchanged; only a standalone public screening audit is added.

```sh
python -B src/emk_signed_response_audit.py --self-test
python -B src/emk_signed_response_audit.py
```

[Exact synthetic certificate](SIGNED_RESPONSE_CERTIFICATE.json). Experimental validation requires independent measurements of both cross coefficients, calibrated comparable units, uncertainty and independently held-out transport checks.
