#include "axiom/finance.hpp"
#include <algorithm>
#include <chrono>
#include <iomanip>
#include <iostream>
#include <random>
#include <vector>
#include <cmath>

using namespace axiom;
void est(const Estimate& e){
    std::cout<<"{\"mean\":"<<e.mean<<",\"se\":"<<e.standard_error<<",\"ci_low\":"<<e.ci_low<<",\"ci_high\":"<<e.ci_high<<",\"paths\":"<<e.paths<<"}";
}
void vec(const Vector& v){std::cout<<"["<<v[0]<<","<<v[1]<<","<<v[2]<<"]";}
void metrics(const Risk& r){std::cout<<"{\"mean_return\":"<<r.mean_return<<",\"var\":"<<r.var<<",\"cvar\":"<<r.cvar<<"}";}
int main(){
    try{
        std::cout<<std::setprecision(17);
        std::mt19937_64 engine(2026);std::normal_distribution<double> normal;
        std::vector<double> draws(1000000);for(auto& z:draws)z=normal(engine);
        Option option{100,100,.05,.2,1};
        const auto bs=black_scholes(option);
        std::cout<<"{\"synthetic\":true,\"options\":{\"analytic_call\":"<<bs.call<<",\"analytic_put\":"<<bs.put<<",\"call_mc\":";
        est(option_mc(option,std::span<const double>(draws).first(500000),true,true));
        std::cout<<",\"put_mc\":";est(option_mc(option,std::span<const double>(draws).first(500000),false,true));
        const Matrix cov{{{.0225,.009,.006},{.009,.04,.018},{.006,.018,.09}}};
        const Vector drift{.04,.07,.10},equal{1./3,1./3,1./3};
        auto calibration=returns(drift,cov,1,20000,11);
        auto test=returns(drift,cov,1,50000,29);
        const auto optimal=min_cvar(calibration,.95,.055);
        std::cout<<"},\"portfolio\":{\"alpha\":0.95,\"minimum_calibration_return\":0.055,\"calibration_n\":20000,\"test_n\":50000,\"equal_weights\":";
        vec(equal);std::cout<<",\"optimized_weights\":";vec(optimal);
        std::cout<<",\"calibration_equal\":";metrics(risk(calibration,equal,.95));
        std::cout<<",\"calibration_optimized\":";metrics(risk(calibration,optimal,.95));
        std::cout<<",\"test_equal\":";metrics(risk(test,equal,.95));
        std::cout<<",\"test_optimized\":";metrics(risk(test,optimal,.95));
        std::cout<<"},\"parallel\":[";
        Market m{100,.05,.2,1};
        auto baseline=sample(m,draws,false);
        double serial=0;
        for(unsigned t:{0,1,2,4,8}){
            std::vector<double> times;Estimate result{};
            for(int i=0;i<5;++i){auto begin=std::chrono::steady_clock::now();
                result=t?parallel_sample(m,draws,false,t):sample(m,draws,false);
                times.push_back(std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-begin).count());}
            std::sort(times.begin(),times.end());
            if(std::abs(baseline.mean-result.mean)>1e-9||std::abs(baseline.standard_error-result.standard_error)>1e-10)throw std::runtime_error("Parallel mismatch");
            if(t==0)serial=times[2];else std::cout<<",";
            std::cout<<"{\"threads\":"<<t<<",\"median_ms\":"<<times[2]<<",\"speedup\":"<<serial/times[2]<<",\"mean\":"<<result.mean<<"}";
        }
        std::cout<<"]}\n";
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
