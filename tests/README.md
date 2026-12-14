<!-- PRIVATE STAGING — not published. -->

# Tests — prospective regression fixtures (NOT_RUN here)

**No fresh checks are run in this curation.** Reported numerical values in this edition are source
results, not re-computations. A historical PASS label is never fresh release evidence; fresh checks
run in the **release environment** on the exact final tree and are recorded there.

## Proposed first integration checks

When a public VisiLang interface and scrubbed fixtures are available, these source-grounded checks
should be implemented **without regrading old experiments**:

1. A state with **zero named-port output and positive energy** remains distinguishable from zero
   state. (See [N1](../experiments/n1-observability/README.md).)
2. A valid **coordinate relabelling** preserves the declared dynamics/readout after consistent
   transforms (class 1).
3. The **local-edge correction** is classified as a **changed constitutive operator** (class 2) and
   produces its source-defined change.
4. A **receiver load** is tracked as a dynamical coupling where applicable.
5. **Passive and driven** work ledgers retain their different balance laws.
6. **Zero, NOT_RUN, unresolved mapping and unqualified prediction** survive round-trip
   independently (distinct typed values — see
   [`../contracts/ternary-fields/`](../contracts/ternary-fields/)).

Run these only in a suitable working checkout with the implementation's accepted interface. This
tree does not supply or execute that checkout.
