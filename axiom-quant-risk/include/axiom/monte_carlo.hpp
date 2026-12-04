#pragma once

#include <cstdint>
#include <span>

namespace axiom {
struct Market {
    double spot;
    double drift;
    double volatility;
    double years;
};

struct Estimate {
    double mean;
    double standard_error;
    double ci_low;
    double ci_high;
    std::uint64_t independent_units;
    std::uint64_t paths;
};

double terminal(const Market& market, double normal);
double exact_mean(const Market& market);
double exact_variance(const Market& market);
Estimate sample(const Market& market, std::span<const double> normals, bool antithetic);
} // namespace axiom
