# Can more shots rescue weak changes?

Exploratory follow-up after the confirmation study. Freeze a second grid of 160 new synthetic worlds, eight quiet runs per world and the same matched weak disturbances. Compare 16, 64, 256 and 1,024 shots per setting. Use nested prefixes within each setting, separate streams for different settings and identical baseline data across budgets. Evaluate all four budgets without optional stopping.

Keep the same pilot, setting menu, shot count for calibration, design and decision logic. Change the uncertainty estimate to support variable batch size. Pool the 3,248 baseline shots at each setting to estimate a mean, sample variance and fourth central moment. For N baseline and n test shots, approximate the mean and variance deviation scales by

    sqrt(v (1/n + 1/N))
    sqrt(max(0, m4 − v²) (1/n + 1/N))

using the baseline variance v and fourth moment m4. The second line uses the empirical variability of squared residuals as a first-order approximation. Use three estimated scales as the screening width. Compare variance with variance, converting the upper limit to standard deviation before calling the existing observer. This heuristic has no guaranteed coverage. Check its quiet behaviour separately. The 16-shot version of this grid controls for the changed calibration method.

Report the first tested size at which each weak mode has at least 90% correct and at most 2% wrong across 480 matched cases, with at most 2% quiet alerts. Retain all smaller budgets. The thresholds evaluate this grid only. They do not define an optimum, estimate an individual observer's confidence, or supply the stage or strength to the observer.
