#include "axiom/finance.hpp"

#include <algorithm>
#include <cmath>
#include <limits>
#include <numeric>
#include <random>
#include <stdexcept>
#include <future>
#include <exception>

namespace axiom {
namespace {
struct Moments {
    std::uint64_t n=0;
    double mean=0,m2=0;
    void add(double value){
        if(!std::isfinite(value))throw std::overflow_error("Nonfinite sample");
        ++n;const double delta=value-mean;mean+=delta/static_cast<double>(n);m2+=delta*(value-mean);
    }
    void merge(const Moments& other){
        if(!other.n)return;
        if(!n){*this=other;return;}
        const double delta=other.mean-mean;
        const auto total=n+other.n;
        m2+=other.m2+delta*delta*static_cast<double>(n)*static_cast<double>(other.n)/static_cast<double>(total);
        mean+=delta*static_cast<double>(other.n)/static_cast<double>(total);n=total;
    }
    Estimate estimate(bool paired)const{
        if(n<2)throw std::invalid_argument("At least two independent units required");
        const double se=std::sqrt(std::max(0.,m2/static_cast<double>(n-1)/static_cast<double>(n)));
        if(!std::isfinite(mean)||!std::isfinite(se))throw std::overflow_error("Nonfinite moments");
        return {mean,se,mean-1.95996398454*se,mean+1.95996398454*se,n,n*(paired?2u:1u)};
    }
};
double cdf(double x){return .5*std::erfc(-x/std::sqrt(2.));}
void validate(const Option& o){
    if(!std::isfinite(o.strike)||!std::isfinite(o.rate)||o.strike<=0)
        throw std::invalid_argument("Invalid option");
    (void)terminal({o.spot,o.rate,o.volatility,o.years},0);
}
void weights_ok(const Vector& w){
    double sum=0;for(double x:w){if(!std::isfinite(x)||x<0)throw std::invalid_argument("Invalid weight");sum+=x;}
    if(std::abs(sum-1)>1e-9)throw std::invalid_argument("Weights must sum to one");
}
}

Prices black_scholes(const Option& o){
    validate(o);
    const double discounted=o.strike*std::exp(-o.rate*o.years);
    if(!std::isfinite(discounted))throw std::overflow_error("Nonfinite discounted strike");
    if(o.years==0||o.volatility==0)return {std::max(o.spot-discounted,0.),std::max(discounted-o.spot,0.)};
    const double scale=o.volatility*std::sqrt(o.years);
    const double d1=(std::log(o.spot/o.strike)+(o.rate+.5*o.volatility*o.volatility)*o.years)/scale;
    const double d2=d1-scale;
    return {o.spot*cdf(d1)-discounted*cdf(d2),discounted*cdf(-d2)-o.spot*cdf(-d1)};
}

Estimate option_mc(const Option& o,std::span<const double> normals,bool call,bool paired){
    validate(o);
    const Market m{o.spot,o.rate,o.volatility,o.years};
    const double discount=std::exp(-o.rate*o.years);
    auto payoff=[&](double z){double s=terminal(m,z);return discount*std::max(call?s-o.strike:o.strike-s,0.);};
    Moments result;
    for(double z:normals){double value=payoff(z);if(paired)value=.5*value+.5*payoff(-z);result.add(value);}
    return result.estimate(paired);
}

Matrix cholesky(const Matrix& cov){
    Matrix l{};
    for(int i=0;i<3;++i)for(int j=0;j<3;++j)
        if(!std::isfinite(cov[i][j])||std::abs(cov[i][j]-cov[j][i])>1e-12)
            throw std::invalid_argument("Covariance must be finite and symmetric");
    for(int i=0;i<3;++i)for(int j=0;j<=i;++j){
        double s=cov[i][j];for(int k=0;k<j;++k)s-=l[i][k]*l[j][k];
        if(i==j){if(s<=0)throw std::invalid_argument("Covariance must be positive definite");l[i][j]=std::sqrt(s);}
        else l[i][j]=s/l[j][j];
    }
    return l;
}

std::vector<Vector> returns(const Vector& drift,const Matrix& cov,double years,std::size_t count,std::uint64_t seed){
    if(!std::isfinite(years)||years<0||count<2||count>10000000)throw std::invalid_argument("Invalid scenario configuration");
    for(double x:drift)if(!std::isfinite(x))throw std::invalid_argument("Invalid drift");
    const auto l=cholesky(cov);
    std::mt19937_64 rng(seed);std::normal_distribution<double> dist;
    std::vector<Vector> output;output.reserve(count);
    for(std::size_t i=0;i<count;++i){
        Vector z{dist(rng),dist(rng),dist(rng)},r{};
        for(int j=0;j<3;++j){
            double correlated=0;for(int k=0;k<=j;++k)correlated+=l[j][k]*z[k];
            r[j]=std::expm1((drift[j]-.5*cov[j][j])*years+std::sqrt(years)*correlated);
            if(!std::isfinite(r[j]))throw std::overflow_error("Nonfinite return");
        }
        output.push_back(r);
    }
    return output;
}

Risk risk(std::span<const Vector> samples,const Vector& w,double alpha){
    weights_ok(w);
    if(samples.empty()||!std::isfinite(alpha)||alpha<=0||alpha>=1)throw std::invalid_argument("Invalid risk sample or alpha");
    std::vector<double> losses;losses.reserve(samples.size());double mean=0;
    for(const auto& s:samples){double r=std::inner_product(s.begin(),s.end(),w.begin(),0.);if(!std::isfinite(r))throw std::invalid_argument("Nonfinite return");mean+=r;losses.push_back(-r);}
    std::sort(losses.begin(),losses.end());
    const double n=static_cast<double>(losses.size());
    const auto index=std::min(losses.size()-1,static_cast<std::size_t>(std::ceil(alpha*n)-1));
    const double mass=(1-alpha)*n;
    const auto whole=static_cast<std::size_t>(std::floor(mass));
    double tail=0;for(std::size_t i=0;i<whole;++i)tail+=losses[losses.size()-1-i];
    if(whole<losses.size())tail+=(mass-whole)*losses[losses.size()-1-whole];
    return {mean/n,losses[index],tail/mass};
}

Vector min_cvar(std::span<const Vector> samples,double alpha,double minimum_mean){
    if(!std::isfinite(minimum_mean))throw std::invalid_argument("Invalid mean constraint");
    Vector best{};double value=std::numeric_limits<double>::infinity();
    for(int i=0;i<=10;++i)for(int j=0;j<=10-i;++j){
        Vector w{i/10.,j/10.,(10-i-j)/10.};const auto r=risk(samples,w,alpha);
        if(r.mean_return>=minimum_mean&&r.cvar<value){best=w;value=r.cvar;}
    }
    if(!std::isfinite(value))throw std::runtime_error("No feasible grid portfolio");
    return best;
}

Estimate parallel_sample(const Market& m,std::span<const double> normals,bool paired,unsigned threads){
    if(threads<1||threads>64||normals.size()<2)throw std::invalid_argument("Invalid parallel configuration");
    (void)exact_mean(m);
    const double center=m.years==0?0:(m.drift-.5*m.volatility*m.volatility)*m.years;
    const double scale=m.years==0?0:m.volatility*std::sqrt(m.years);
    // Fixed chunk boundaries and merge order make the result independent of thread count.
    constexpr std::size_t chunk=16384;
    const std::size_t blocks=(normals.size()+chunk-1)/chunk;
    std::vector<Moments> partial(blocks);
    std::vector<std::exception_ptr> errors(blocks);
    std::vector<std::future<void>> workers;
    for(unsigned t=0;t<std::min<std::size_t>(threads,blocks);++t){
        workers.emplace_back(std::async(std::launch::async,[&,t]{
            const auto stride=std::min<std::size_t>(threads,blocks);
            for(std::size_t b=t;b<blocks;b+=stride){
                try{
                    for(std::size_t i=b*chunk;i<std::min(normals.size(),(b+1)*chunk);++i){
                        const double z=normals[i];if(!std::isfinite(z))throw std::invalid_argument("Invalid normal draw");
                        double v=m.spot*std::exp(center+scale*z);
                        if(paired)v=.5*v+.5*m.spot*std::exp(center-scale*z);
                        partial[b].add(v);
                    }
                }catch(...){errors[b]=std::current_exception();}
            }
        }));
    }
    for(auto& worker:workers)worker.get();
    Moments total;
    for(std::size_t b=0;b<blocks;++b){if(errors[b])std::rethrow_exception(errors[b]);total.merge(partial[b]);}
    return total.estimate(paired);
}
}
