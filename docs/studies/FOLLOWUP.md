# Second design after seeing the two failures

The original temporal test missed all twelve equal-clock cases and selected the instrument response in all twelve instrument cases. Freeze the original rule. Use fresh seeds 101–112 at noise 0.001, with the same drive and holdout sizes. Use two readings of the same release with sensor input polarity reversed before a shared downstream offset. The cost is two readings per pilot and retained channel, with identical state assumed. Each read gets independent noise.

Split each pair into odd and even parts. Fit the odd edge readings from the six junction readings at the same times across independent releases. Search the unexplained *spatial* residual for one signed combination using the original threshold with the per-read noise as a conservative scale. Keep the original predictor. Only after this choice examine the independent witness.

Expect the equal-clock state to be recovered with error below 0.10 and fewer than three distinct temporal modes. Expect a polarity-even sensor relaxation to be rejected. Add a polarity-odd upstream artifact and a locked preparation where the third state is proportional to the second with the same clock. These test the limits of the new rule. The independent witness is still required. This is exploratory work designed in response to the first results.
