#pragma once
#include "axiom/monte_carlo.hpp"
#include <array>
#include <span>
#include <vector>

namespace axiom {
struct Option {
    double spot, strike, rate, volatility, years;
};
struct Prices {double call,put;};
Prices black_scholes(const Option& option);
Estimate option_mc(const Option& option,std::span<const double> normals,bool call,bool antithetic);

using Vector=std::array<double,3>;
using Matrix=std::array<Vector,3>;
Matrix cholesky(const Matrix& covariance);
std::vector<Vector> returns(const Vector& drift,const Matrix& covariance,double years,
                            std::size_t count,std::uint64_t seed);
struct Risk {double mean_return,var,cvar;};
Risk risk(std::span<const Vector> returns,const Vector& weights,double alpha);
Vector min_cvar(std::span<const Vector> returns,double alpha,double minimum_mean);
Estimate parallel_sample(const Market& market,std::span<const double> normals,bool antithetic,unsigned threads);
}
