# OmegaPlus04c — finite Dirichlet polynomial uniqueness

Status: mathematical argument for review, not Lean-verified.

For a finite coefficient list a, define F_a(s)=sum_{n=1}^N a_n exp(-s log n).
This is entire, since each summand is entire. Pad two lists with zeroes to the same length.
If F_a(t)=F_b(t) for all real t>=0 and the padded lists differ, let m be the smallest index with c_m=a_m-b_m != 0.
Multiplying the difference by m^t gives

    0 = c_m + sum_{n>m} c_n (m/n)^t.

As t tends to positive infinity, every term in the finite sum tends to zero, hence c_m=0, a contradiction.
Thus all padded coefficients agree. For the positive prime-marked coefficients, trailing zero ambiguity is impossible, so the original lengths agree as well. The empty list is included.

The indexed coefficient inverse already checked in Lean then yields equality of the bit lists. This establishes injectivity of the mathematical map into entire functions, not recovery from a finite-precision sample of the function. No Riemann hypothesis is used. The WAV implementation serializes coefficients, not values of F. No physical or neural transfer follows.

## Next verification targets
Formalize finite exponential sums and their real-axis limits in a suitable analysis library, subject to separate authorization if the existing no-Mathlib constraint must change. Until then the analytic argument remains a human-readable proof, separate from the verified coefficient theorems.
