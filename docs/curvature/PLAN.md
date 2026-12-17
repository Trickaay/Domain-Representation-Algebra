# Can the observer infer the geometry of its measurements?

DISCRIMINATING_TEST_DEFINED · Synthetic test fixed before running the grid

## Decision

Decide whether one signed constant curvature can explain both the growth of geodesic circles and the rotation of a transported tangent direction. Estimate uncertainty from repeated shots at each setting. Require a prediction on a larger circle and then on a separate distance channel. Preserve a genuinely undecided outcome. This tests local consistency in an oriented two-dimensional patch.

**Shoshin.** A change in the reader or a direction-independent spin can change apparent geometry. A stronger rival is a flat patch with two coordinated readouts that reproduce all the circle and rotation records of a curved one.

**Pinocchio.** A ring encoder alone cannot distinguish a curved world from that same length law programmed into a flat instrument. Reverse the traversal while keeping its duration fixed. Check a second radius without refitting. If both channels are copied, measure the shortest surface distance between points separated by a quarter turn on the larger circle with an independent instrument. A shared corruption of that instrument defeats the test. The observer must return identical decisions on identical records.

## Contract

- A calibrated geodesic radius r = 0.57 in length units and an oriented local frame are supplied. K has inverse length squared units. Report circumference divided by 2π in length units, unwrapped rotation in turns, and surface distances in length units. Use independent additive Gaussian errors with scales hidden from the observer. Permit an unknown additive rotation common to a matched forward, reverse and stationary triple. Treat time-even rotation as a control. No unknown radial scale, orientation flip or angle wrap is included.
- At r form the odd rotation H from the third cyclic difference of the triple divided by two. Let S be the mean reduced circumference. Estimate K by (2H−H²)/S². Use sample standard errors with first-order propagation. Report ±3 standard error bands, check actual coverage, and declare a flat-compatible result only when the band includes zero and lies within ±0.035. Otherwise return a resolved sign if zero is excluded or remain unresolved. The resolution and multiplier are design choices. Learn no calibration from the target labels.
- Freeze the estimate. Use constant-curvature doubling laws to predict S and H at 2r. Check the known-radius length relation, both doubled predictions, and the independent quarter-turn distance. Flag an absolute residual over 3.5 propagated standard errors. Record the first circle-only decision separately from the challenged decision. Preserve absent channels. Check directional symmetry against the stationary control separately. No training on either holdout.
- Compare 16 and 128 shots per setting on nested records. Draw 120 matched sets at each budget. Each set contains a sphere and a hyperbolic patch of equal random |K| between 0.18 and 0.62, a plane, and a weak signed curvature of magnitude 0.005. Draw the error scales independently of the curvature. Include a flat length imitation, a direction-dependent rotation imitation, a flat double imitation, a complete copy including the distance channel, a direction-independent rotation on a plane, and a radially varying surface outside the constant model. Alternate the sign of the imitation across sets. Retain wrong, conflicting and unresolved cases.
- For negative K, compare the inferred ball distance with ordinary Euclidean addition on the same orthogonal radial legs. Check an independent constant-curvature distance formula and the near-flat limit. No conclusion that a coordinate system is uniquely necessary.
- Success criteria at 128 shots. At least 90% of each clearly curved group must recover its sign and pass both holdouts, at least 90% of planes must be flat-compatible after checks, and at least 95% of each constant group's nominal bands must contain its true K. The separate distance should reject at least 90% of double imitations and the fully copied control must remain observationally identical. Report the weaker and variable cases regardless of outcome. No post hoc tuning or claim of physical validation.

Stop after these comparisons. Further tests go in a separately labelled follow-up.
