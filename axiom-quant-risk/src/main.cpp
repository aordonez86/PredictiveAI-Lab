#include "axiom/monte_carlo.hpp"

#include <algorithm>
#include <chrono>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
double number(const char* arg){
    std::size_t used=0; const std::string text(arg);
    const double result=std::stod(text,&used);
    if(used!=text.size())throw std::invalid_argument("Malformed number");
    return result;
}
std::uint64_t integer(const char* arg){
    std::size_t used=0; const std::string text(arg);
    if(text.empty()||text.find_first_not_of("0123456789")!=std::string::npos)throw std::invalid_argument("Expected unsigned integer");
    const auto result=std::stoull(text,&used);
    if(used!=text.size())throw std::invalid_argument("Malformed integer");
    return result;
}
}

int main(int argc,char** argv) {
    try {
        if (argc!=4 && argc!=7) {
            throw std::invalid_argument("Usage: axiom_mc spot drift volatility years paths seed (or: axiom_mc normal-file spot volatility)");
        }
        std::vector<double> draws;
        axiom::Market market{};
        if (argc==7) {
            market={number(argv[1]),number(argv[2]),number(argv[3]),number(argv[4])};
            const auto count=integer(argv[5]);
            const auto seed=integer(argv[6]);
            if(count<4||count>10000000||count%2) throw std::invalid_argument("Draw count must be even and 4..10000000");
            std::mt19937_64 rng(seed);
            std::normal_distribution<double> normal;
            draws.reserve(count);
            for(std::uint64_t i=0;i<count;++i)draws.push_back(normal(rng));
        } else {
            market={number(argv[2]),.05,number(argv[3]),1.0};
            std::ifstream stream(argv[1]);
            if(!stream)throw std::runtime_error("Cannot open normal draws");
            std::string token;
            while(stream>>token) {
                if(draws.size()>=10000000)throw std::invalid_argument("Draw limit exceeded");
                draws.push_back(number(token.c_str()));
            }
            if(!stream.eof()||draws.size()<4||draws.size()%2)throw std::invalid_argument("Invalid draw file");
        }
        const auto measure=[&](std::span<const double> values,bool antithetic){
            std::vector<double> times;
            axiom::Estimate result{};
            for(int i=0;i<5;++i){
                auto start=std::chrono::steady_clock::now();
                result=axiom::sample(market,values,antithetic);
                times.push_back(std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-start).count());
            }
            std::sort(times.begin(),times.end());
            std::cout<<"{\"mean\":"<<result.mean<<",\"se\":"<<result.standard_error
                     <<",\"ci_low\":"<<result.ci_low<<",\"ci_high\":"<<result.ci_high
                     <<",\"independent_units\":"<<result.independent_units<<",\"paths\":"<<result.paths
                     <<",\"median_ms\":"<<times[2]<<"}";
        };
        // Equal even path budgets: one independent draw per ordinary path, one per pair for antithetic.
        std::cout<<std::setprecision(17)<<"{\"analytic_mean\":"<<axiom::exact_mean(market)
                 <<",\"analytic_variance\":"<<axiom::exact_variance(market)<<",\"ordinary\":";
        measure(draws,false);
        std::cout<<",\"antithetic\":";
        measure(std::span<const double>(draws).first(draws.size()/2),true);
        std::cout<<"}\n";
        return 0;
    } catch(const std::exception& error) {
        std::cerr<<error.what()<<'\n';
        return 1;
    }
}
