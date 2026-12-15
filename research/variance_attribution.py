"""Discrete gamma-weighted variance attribution (not exact hedge P&L)."""
import numpy as np

def variance_attribution(spots, gammas, implied_vols, dt):
    """Return per-interval long-option variance attribution in currency units.

    Inputs are pre-interval gamma and annualised implied volatility, positive
    spot observations and year fractions. Uses simple realised returns.
    Excludes financing residuals, vega, jumps and transaction costs.
    """
    s, g, v, t = map(lambda x: np.asarray(x, dtype=float),
                     (spots, gammas, implied_vols, dt))
    if s.ndim != 1 or len(s) < 2 or any(x.shape != (len(s)-1,) for x in (g,v,t)):
        raise ValueError("Expected one observation per interval")
    if not all(np.all(np.isfinite(x)) for x in (s,g,v,t)):
        raise ValueError("Inputs must be finite")
    if np.any(s <= 0) or np.any(v < 0) or np.any(t <= 0):
        raise ValueError("Invalid spot, volatility or year fraction")
    realised = (np.diff(s)/s[:-1])**2
    implied = v**2*t
    weights = 0.5*g*s[:-1]**2
    return weights*(realised-implied)

if __name__ == "__main__":
    np.testing.assert_allclose(variance_attribution([100,100],[0.02],[0.2],[0.25]),[-1.0])
    np.testing.assert_allclose(variance_attribution([100,110],[0.02],[0.2],[0.25]),[0.0],atol=1e-12)
    np.testing.assert_allclose(variance_attribution([100,120],[0.02],[0.2],[0.25]),[3.0])
    print("Analytical attribution checks passed")
