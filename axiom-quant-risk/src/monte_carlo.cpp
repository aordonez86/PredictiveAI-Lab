#include "axiom/monte_carlo.hpp"

#include <cmath>
#include <stdexcept>

namespace axiom {
namespace {
void validate(const Market& m) {
    if (!std::isfinite(m.spot) || !std::isfinite(m.drift) ||
        !std::isfinite(m.volatility) || !std::isfinite(m.years) ||
        m.spot <= 0 || m.volatility < 0 || m.years < 0) {
        throw std::invalid_argument("Invalid market parameters");
    }
}

double checked(double x) {
    if (!std::isfinite(x)) {
        throw std::overflow_error("Nonfinite simulation result");
    }
    return x;
}
}

double terminal(const Market& m, double z) {
    validate(m);
    if (!std::isfinite(z)) throw std::invalid_argument("Invalid normal draw");
    if(m.years==0)return m.spot;
    return checked(m.spot * std::exp((m.drift - 0.5*m.volatility*m.volatility)*m.years
                                   + m.volatility*std::sqrt(m.years)*z));
}

double exact_mean(const Market& m) {
    validate(m);
    return checked(m.spot * std::exp(m.drift*m.years));
}

double exact_variance(const Market& m) {
    const double mean=exact_mean(m);
    if(m.years==0||m.volatility==0)return 0;
    const double scale=mean*std::sqrt(std::expm1(m.volatility*m.volatility*m.years));
    return checked(scale*scale);
}

Estimate sample(const Market& m, std::span<const double> normals, bool antithetic) {
    validate(m);
    if (normals.size()<2) throw std::invalid_argument("At least two independent draws required");
    if(m.years==0){
        for(double z:normals)if(!std::isfinite(z))throw std::invalid_argument("Invalid normal draw");
        const auto n=static_cast<std::uint64_t>(normals.size());
        return {m.spot,0,m.spot,m.spot,n,n*(antithetic?2u:1u)};
    }
    const double center=(m.drift-0.5*m.volatility*m.volatility)*m.years;
    const double scale=m.volatility*std::sqrt(m.years);
    double mean=0, m2=0;
    std::uint64_t n=0;
    for (double z : normals) {
        if (!std::isfinite(z)) throw std::invalid_argument("Invalid normal draw");
        double value=checked(m.spot*std::exp(center+scale*z));
        if (antithetic) {
            const double opposite=checked(m.spot*std::exp(center-scale*z));
            value=0.5*value+0.5*opposite;
        }
        ++n;
        const double delta=value-mean;
        mean+=delta/static_cast<double>(n);
        m2+=delta*(value-mean);
    }
    const double se=checked(std::sqrt(m2/static_cast<double>(n-1)/static_cast<double>(n)));
    return {mean,se,mean-1.95996398454*se,mean+1.95996398454*se,n,n*(antithetic?2u:1u)};
}
} // namespace axiom
