"""Python calls the compiled C++ engine without duplicating the pricing logic."""
import axiom_native as axiom

option = axiom.Option(100.0, 100.0, 0.05, 0.20, 1.0)
prices = axiom.black_scholes(option)
print(f"European call: {prices.call:.6f}; put: {prices.put:.6f}")

covariance = [[.0225,.009,.006],[.009,.04,.018],[.006,.018,.09]]
scenarios = axiom.returns([.04,.07,.10],covariance,1.0,20000,11)
weights = axiom.min_cvar(scenarios,.95,.055)
risk = axiom.risk(scenarios,weights,.95)
print(f"Synthetic grid weights: {weights}; calibration CVaR: {risk.cvar:.4%}")
