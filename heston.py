"""Full-truncation Euler variance and log-Euler spot simulation."""
from math import exp, sqrt, isfinite
from random import Random

def paths(s=100., v0=.04, kappa=2., theta=.04, xi=.3, rho=-.7,
          r=.03, t=1., steps=252, count=1000, seed=42):
    """Yield (spot, nonnegative variance) histories under risk-neutral Heston.
    
    The latent Euler variance may be negative; coefficients use its positive part.
    This is a discretisation, not an exact Heston sampler.
    """
    if not all(isfinite(x) for x in (s,v0,kappa,theta,xi,rho,r,t)):
        raise ValueError("Finite parameters required")
    if s<=0 or t<=0 or min(v0,kappa,theta,xi)<0 or abs(rho)>1:
        raise ValueError("Invalid Heston parameters")
    if not isinstance(steps,int) or not isinstance(count,int) or min(steps,count)<1:
        raise ValueError("Positive integer steps and count required")
    rng=Random(seed)
    dt=t/steps
    for _ in range(count):
        spot,v=s,v0
        history=[(spot,v)]
        for j in range(steps):
            z1,z2=rng.gauss(0,1),rng.gauss(0,1)
            vp=max(v,0.)
            spot*=exp((r-.5*vp)*dt+sqrt(vp*dt)*z1)
            v+=kappa*(theta-vp)*dt+xi*sqrt(vp*dt)*(rho*z1+sqrt(1-rho*rho)*z2)
            history.append((spot,max(v,0.)))
        yield history
