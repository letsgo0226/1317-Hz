Actual Lean 4.19.0, commit 6caaee842e94, warnings as errors. 14 distinct
requested theorem names compiled at first attempt; standard propext and
Quot.sound only, no custom axioms or unfinished proof. The proof is a
typed expression/stack machine reference subset, not a refinement proof
of Python compiler or native G.runs. NativeOperationalSemantics is the
explicit stack Step relation equivalence, not G shell operational
semantics; actual G.run is computationally tested separately.
CompilerCorrectness and SimulationRelation cover typed integer addition
and Boolean not through a strengthened continuation theorem with partial
checked arithmetic. SegmentedExecutionInvariant proves abstract list
append sequencing. ComputationalConjugacy is the explicit tagged codec
commutation, not universal computable conjugacy. TensorRoundTrip is
24×439 finite coordinate identity. Capability/Bootstrap/ImmutableCore/
Checkpoint reflect a separate pure bounded state, no OS/authenticity claims.
