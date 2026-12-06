"""Illustrative supervised duration regression, fully synthetic data."""
import json
import numpy as np

rng = np.random.default_rng(2026)
size = 1200
quantity = rng.integers(1, 25, size)
complexity = rng.integers(1, 5, size)
machine = rng.integers(0, 4, size)
operator = rng.uniform(.6, 1.4, size)
x = np.column_stack([np.ones(size), quantity, complexity, quantity*complexity,
                     operator, np.eye(4)[machine][:,1:]])
y = 3 + .6*quantity + 2*complexity + .12*quantity*complexity - 3*operator + machine + rng.normal(0,2,size)
y = np.maximum(y, 1)
train, test = x[:900], x[900:]
weights = np.linalg.lstsq(train, y[:900], rcond=None)[0]
pred = np.maximum(test @ weights,1)
baseline = np.full(300, np.mean(y[:900]))
print(json.dumps({'data':'synthetic', 'train':900,'test':300,
    'mae_baseline':float(np.mean(abs(y[900:]-baseline))),
    'mae_regression':float(np.mean(abs(y[900:]-pred)))},indent=2))
