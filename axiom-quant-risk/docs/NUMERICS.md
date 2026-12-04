# Numerical specification

For dS = mu S dt + sigma S dW, Itô's formula gives d log S = (mu - sigma²/2)dt + sigma dW. Exact terminal sampling therefore avoids time-discretization bias under this assumed model. The analytic moments follow from E exp(aZ) = exp(a²/2).

For ordinary observations use unbiased sample variance with n-1 denominator and standard error s/sqrt(n). For antithetic path pairs Y = (S(Z)+S(-Z))/2, estimate the same expectation using n/2 independent pairs for total path budget n. Analytic pair variance equals E[S]²(cosh(sigma² T)-1); at equal total paths the theoretical estimator variance reduction factor is Var(S)/(2 Var(Y)). At zero volatility or zero maturity variance is zero and the ratio is not meaningful. Benchmark uses positive volatility.

Welford updates avoid subtracting large nearly equal raw moments. Input validation rejects nonfinite parameters, negative time/volatility, nonpositive spot, too few draws and nonfinite simulation outputs. Extremely large finite inputs may still exceed floating-point range and are rejected. Underflow can occur for extreme negative exponents; this prototype targets ordinary finite parameter regimes and is not a certified numerical library.

The reported CI covers the expectation conditional on the hypothetical model. The comparison uses common random numbers and equal path counts, not independent measurements across methods. The performance comparison uses a Python scalar loop, not vectorized libraries. The synthetic fixture has no external data provenance or restrictions. Code license awaits maintainer selection.
