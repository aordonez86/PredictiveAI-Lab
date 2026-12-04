#include "axiom/finance.hpp"
#include <cmath>
#include <iostream>
#include <stdexcept>
#include <vector>

void require(bool ok,const char* m){if(!ok)throw std::runtime_error(m);}
int main(){
    using namespace axiom;
    try{
        Option o{100,100,.05,.2,1};auto p=black_scholes(o);
        require(std::abs(p.call-10.450583572)<1e-8,"BS call");
        require(std::abs(p.put-5.573526022)<1e-8,"BS put");
        require(std::abs(p.call-p.put-(100-100*std::exp(-.05)))<1e-10,"parity");
        require(black_scholes({100,90,.05,.2,0}).call==10,"expiry payoff");
        require(std::abs(black_scholes({100,100,.05,0,1}).call-(100-100*std::exp(-.05)))<1e-10,"zero volatility");
        Matrix cov{{{.04,.01,0},{.01,.09,.02},{0,.02,.16}}};auto l=cholesky(cov);
        for(int i=0;i<3;++i)for(int j=0;j<3;++j){double s=0;for(int k=0;k<3;++k)s+=l[i][k]*l[j][k];require(std::abs(s-cov[i][j])<1e-12,"Cholesky");}
        bool rejected=false;try{cholesky({{{1,2,0},{2,1,0},{0,0,1}}});}catch(const std::invalid_argument&){rejected=true;}require(rejected,"non PD");
        std::vector<Vector> observations{{-.1,0,0},{-.2,0,0},{.1,0,0},{.2,0,0}};
        auto r=risk(observations,{1,0,0},.625);
        require(std::abs(r.cvar-(.2+.5*.1)/1.5)<1e-12,"fractional tail");
        auto draws=std::vector<double>(40000,.5);draws[0]=-1;
        auto serial=sample({100,.05,.2,1},draws,false);
        auto parallel=parallel_sample({100,.05,.2,1},draws,false,2);
        require(std::abs(serial.mean-parallel.mean)<1e-9,"parallel parity");
        require(parallel.mean==parallel_sample({100,.05,.2,1},draws,false,4).mean,"thread reproducibility");
        require(option_mc({100,90,.05,.2,0},draws,true,true).mean==10,"MC expiry");
        auto s=returns({.04,.06,.08},cov,1,100,12);
        require(s==returns({.04,.06,.08},cov,1,100,12),"seed");
        auto w=min_cvar(s,.95,-1);
        require(std::abs(w[0]+w[1]+w[2]-1)<1e-9,"grid feasible");
        std::cout<<"Advanced checks passed\n";
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
