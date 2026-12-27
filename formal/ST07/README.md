# G–Ω ST07: Universality does not determine individual identity

Given an arbitrary deterministic simulator with an exact encoding-based simulation property, add a reserved probe input to construct two wrappers. On all simulation inputs the wrappers delegate to the same simulator, at the same step index. On the reserved probe they halt with distinct Boolean outputs. Both satisfy the same relative universality property, but their observable behavior differs. A decoder whose only observation is the truth of that property cannot identify both behaviors.

In the stipulated uniform distribution over the two distinct candidates, the identity has one bit of Shannon entropy; the universality observation has zero entropy and conditioning on it leaves one bit. This is a concrete two-candidate model, not an entropy claim about all machines or physical systems.

**Scope:** Lean constructs deterministic configuration systems and proves a conditional behavioral theorem for a supplied simulator and specified program semantics/encoding. It does not construct a classical single-tape universal Turing machine or prove that the original G is universal. In standard TM semantics the corresponding wrapper can be implemented by a finite prefix/probe interface, but the equivalence to a particular tape model is not proved here. Universality by itself is insufficient for unique identification; this does not refute the possibility that a universal machine has additional self-identity properties. Nor does it establish premise-free identity or the unique identification of an unknown G.

The original 1317-byte G, ST06 Lean source and verification script retain their exact content. The public Ubuntu runner uses the pinned ST06.1 checkout, Lean and Mathlib. The ST07 workflow reruns ST06 and audits all ST07 declarations without admitted propositions or new foundational assumptions. A green run is required before reporting machine-checked success.

- Source: Counterexample.lean
- Audit: verify.py
- Prior evidence: https://github.com/letsgo0226/1317-Hz/actions/runs/52112632016
