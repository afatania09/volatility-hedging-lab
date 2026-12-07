"""Heston European call pricing by midpoint Fourier quadrature."""
import cmath
import math
from pricing import price_greeks

def characteristic(u,s,t,r,v,kappa,theta,xi,rho):
    if xi==0:
        integrated=theta*t+(v-theta)*(-math.expm1(-kappa*t))/kappa if kappa else v*t
        return cmath.exp(1j*u*(math.log(s)+r*t)-.5*(u*u+1j*u)*integrated)
    b=kappa-rho*xi*1j*u
    d=cmath.sqrt(b*b+xi*xi*(u*u+1j*u))
    g=(b-d)/(b+d)
    e=cmath.exp(-d*t)
    c=1j*u*(math.log(s)+r*t)+kappa*theta/xi**2*((b-d)*t-2*cmath.log((1-g*e)/(1-g)))
    D=(b-d)/xi**2*(1-e)/(1-g*e)
    return cmath.exp(c+D*v)

def call_price(s=100.,k=100.,t=1.,r=.03,v=.04,kappa=2.,theta=.04,xi=.3,rho=-.7,upper=150.,nodes=2048):
    """Finite-cutoff quadrature; convergence must be checked for each regime."""
    if not all(math.isfinite(x) for x in (s,k,t,r,v,kappa,theta,xi,rho,upper)):
        raise ValueError("Finite parameters required")
    if min(s,k,t,upper)<=0 or min(v,theta,xi)<0 or kappa<=0 or abs(rho)>=1 or not isinstance(nodes,int) or nodes<1:
        raise ValueError("Invalid parameters")
    if xi==0:
        integrated=theta*t+(v-theta)*(-math.expm1(-kappa*t))/kappa
        if integrated<=0:
            return max(s-k*math.exp(-r*t),0.)
        return price_greeks(s,k,t,r,math.sqrt(integrated/t))["price"]
    h=upper/nodes
    p1=p2=0.
    forward=s*math.exp(r*t)
    for j in range(nodes):
        u=(j+.5)*h
        weight=cmath.exp(-1j*u*math.log(k))/(1j*u)
        p1+=(weight*characteristic(u-1j,s,t,r,v,kappa,theta,xi,rho)/forward).real
        p2+=(weight*characteristic(u,s,t,r,v,kappa,theta,xi,rho)).real
    return s*(.5+h*p1/math.pi)-k*math.exp(-r*t)*(.5+h*p2/math.pi)

def delta_variance(**kwargs):
    """Central finite-difference spot delta and sensitivity to initial variance."""
    p=dict(kwargs)
    s=p.pop("s",100.)
    v=p.pop("v",.04)
    hs=s*1e-4
    hv=min(1e-5,v/2)
    if hv<=0: raise ValueError("Positive variance required for central difference")
    delta=(call_price(s=s+hs,v=v,**p)-call_price(s=s-hs,v=v,**p))/(2*hs)
    variance=(call_price(s=s,v=v+hv,**p)-call_price(s=s,v=v-hv,**p))/(2*hv)
    return delta,variance
