# Stress test after the first replay

The initial mixed tests found all the later pairs. Two limits deserve a separate check. First, exactly matching an amplitude is a strong assumption. Second, matching a clock during one acquisition need not give a reliable long-range forecast.

Freeze the mixed model learned from each of the twelve discovery recordings. In the A to B direction repeat the later scoring unchanged, then add an extra delay to B of 0.25, 0.5 and 1 tick. Separately displace just the first amplitude of every B return by 0.001 in the observed units. Keep the same 0.35-tick gate and the exact vector rule. Record correct, false and missed pairs. This tests the chosen scoring rule, without fitting new noise tolerances or attributing a physical cause.

Also construct a shared-source control. A producer emits two scheduled records independently from the same prepared vector and two precomputed clock functions. These logs can exactly duplicate a directly transferred stream. The observer cannot discriminate those two explanations from identical observations.
