"""Black-box calibration, search over probe settings, and blinded inference."""
from collections import defaultdict
from functools import lru_cache
from math import ceil, sqrt
from statistics import fmean

STAGES = ('reader','interaction','system')
LIVE = (1,0)
MENU = ((-1,0), (0,0), (0,1), (-1,1))
BATCH = 16
REPEATS = 199
PILOT = 64


def features(values):
    mean = fmean(values)
    sd = sqrt(sum((x-mean)**2 for x in values)/(len(values)-1))
    return mean, sd


def cutoff(scores, coverage=.99):
    rank = ceil((len(scores)+1)*coverage)
    if rank > len(scores):
        raise ValueError('Too few control batches')
    return sorted(scores)[rank-1]


def signature(stage, setting, mode):
    """Normalised change under the declared single-stage model."""
    p, q = setting
    v = {'reader':1,'interaction':p+q,'system':p}[stage]
    return v if mode == 'shift' else v*v


@lru_cache(None)
def design(mode, menu=MENU, stages=STAGES):
    """Exhaustive small tree, first minimise worst depth then sum of depths."""
    if len(stages) == 1:
        return (0,0,None)
    plans = []
    for setting in menu:
        groups = defaultdict(list)
        for stage in stages:
            groups[signature(stage,setting,mode)].append(stage)
        if len(groups) == 1:
            continue
        children = [design(mode,menu,tuple(group)) for group in groups.values()]
        if all(child is not None for child in children):
            plans.append((1+max(c[0] for c in children),
                          len(stages)+sum(c[1] for c in children),setting))
    return min(plans) if plans else None


def calibrate(sample):
    """No hidden parameters, change labels or simulator identity are accessible."""
    null = fmean(sample(0,0,PILOT))
    base = fmean(sample(1,0,PILOT))
    auxiliary = fmean(sample(0,1,PILOT))
    if auxiliary <= null or base <= null:
        raise ValueError('No positive response to a calibration input')
    reference = (base-null)/(auxiliary-null)
    bands = {}
    for setting in (LIVE, *MENU):
        p,q = setting
        def repeat(n):
            return sample(p,q*reference,n)
        mu = fmean(repeat(PILOT))
        pairs = [features(repeat(BATCH)) for _ in range(REPEATS)]
        bands[setting] = (mu,cutoff([abs(m-mu) for m,s in pairs]),
                         cutoff([s for m,s in pairs]))
    return reference, bands


def observe(calibration, sample, n=BATCH):
    """Select a probe after the passive batch. A tie remains unresolved."""
    reference, bands = calibration
    trace = []
    def ask(setting):
        p,q = setting
        mean, sd = features(sample(p,q*reference,n))
        mu, radius, upper = bands[setting]
        trace.append((setting,mean-mu,radius,sd,upper))
        return mean-mu, radius, sd > upper
    delta, radius, broad = ask(LIVE)
    if not broad and abs(delta) <= radius:
        return 'quiet', trace
    mode = 'scatter' if broad else 'shift'
    stages = STAGES
    while len(stages)>1:
        plan = design(mode,MENU,stages)
        if plan is None:
            return 'unresolved', trace
        probe = plan[2]
        step, limit, wide = ask(probe)
        if mode == 'scatter':
            # Registered ternary menu has only 0 and 1 squared responses.
            stages = tuple(k for k in stages if signature(k,probe,mode)==int(wide))
        elif wide:
            return 'unresolved', trace
        else:
            allowed = []
            for k in stages:
                factor = signature(k,probe,mode)
                if abs(step-factor*delta) <= limit+abs(factor)*radius:
                    allowed.append(k)
            stages = tuple(allowed)
            if len(stages)!=1:
                return 'unresolved', trace
    return mode+'_'+stages[0] if stages else 'unresolved', trace
