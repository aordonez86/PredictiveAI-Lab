# METRON — Measurement Uncertainty Intelligence

Research prototype for civil measurement assurance. Compares first-order covariance propagation and Monte Carlo uncertainty intervals on three synthetic scalar models: linear transfer, correlated product and a quadratic model at zero gradient. The latter is a counterexample to assuming first-order propagation always captures uncertainty.

## Reproduction

Python 3.12 and a C++20 compiler (`g++`) are required. No Python packages are required. From this directory:

```sh
python -m unittest -v
python metron.py
python ../scripts/render_assurance_labs.py metron-uncertainty
```

Open `index.html` for the static report. The C++ sampler is compiled in a disposable directory, uses MT19937 with explicit Box–Muller transformation, and produces paired draws. Separate seeds generate 60,000 reference and 60,000 holdout draws. Python computes exact analytic Gaussian moments, first-order intervals and empirical 95% equal-tail intervals. Coverage is evaluated only on holdout samples.

## Mathematical model and scope

For scalar differentiable f, first-order variance is grad(f)^T Sigma grad(f). Inputs X and Y have means 10 and 5, standard deviations 2 and 1.5, correlation 0.7. The linear model is X+0.2Y, the product is XY, and the quadratic model is Z² for standard normal Z. For the correlated product, E[XY]=mu_X mu_Y+cov(X,Y), and Var[XY]=mu_X² var(Y)+mu_Y² var(X)+2 mu_X mu_Y cov(X,Y)+var(X)var(Y)+cov(X,Y)². The quadratic has exact mean 1 and variance 2; the derivative at zero vanishes.

All models are dimensionless synthetic examples inspired by measurement transfer functions. The project does not certify sensors, estimate real calibration error, or determine infrastructure safety. Sampling error and floating-point differences remain; the reported rounded results are reproducible on the tested compiler. Independent calibration data and model validation are needed for practical use.

Source: [JCGM 101:2008, Monte Carlo propagation of distributions](https://www.bipm.org/en/doi/10.59161/jcgm101-2008). Original synthetic data, repository license applies to code.
