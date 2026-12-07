#include "axiom/monte_carlo.hpp"

#include <array>
#include <cmath>
#include <iostream>
#include <limits>
#include <stdexcept>

void require(bool ok,const char* what){if(!ok)throw std::runtime_error(what);}

int main(){
    try{
        axiom::Market deterministic{100,.05,0,1};
        require(std::abs(axiom::terminal(deterministic,1)-100*std::exp(.05))<1e-12,"zero volatility");
        require(axiom::exact_variance(deterministic)==0,"zero variance");
        const double large_variance=axiom::exact_variance({1e160,0,1e-10,1});
        require(std::abs(large_variance/1e300-1)<1e-12,"finite variance with large mean");
        std::array<double,4> draws{-1,0,1,2};
        require(axiom::sample(deterministic,draws,false).standard_error==0,"zero SE");
        axiom::Market m{100,.05,.2,1};
        require(std::abs(axiom::exact_mean(m)-105.1271096376)<1e-9,"analytic mean");
        auto a=axiom::sample(m,draws,true);
        require(a.paths==8&&a.independent_units==4,"pair accounting");
        double pairs=0;
        for(double z:draws)pairs+=(axiom::terminal(m,z)+axiom::terminal(m,-z))/2;
        require(std::abs(a.mean-pairs/4)<1e-12,"pair mean");
        double squares=0;
        for(double z:draws){double v=(axiom::terminal(m,z)+axiom::terminal(m,-z))/2-a.mean;squares+=v*v;}
        require(std::abs(a.standard_error-std::sqrt(squares/12))<1e-12,"pair variance");
        require(axiom::terminal({100,.05,.2,0},1)==100,"zero maturity");
        require(axiom::sample({100,.05,.2,0},draws,true).mean==100,"zero time estimate");
        require(axiom::exact_variance({100,.05,.2,0})==0,"zero time variance");
        bool rejected=false;
        try{axiom::sample({100,0,-.2,1},draws,false);}catch(const std::invalid_argument&){rejected=true;}
        require(rejected,"negative volatility rejected");
        rejected=false;
        try{axiom::sample(m,std::span<const double>(draws).first(1),false);}catch(const std::invalid_argument&){rejected=true;}
        require(rejected,"too few draws");
        rejected=false;
        draws[0]=std::numeric_limits<double>::infinity();
        try{axiom::sample(m,draws,false);}catch(const std::invalid_argument&){rejected=true;}
        require(rejected,"nonfinite draw");
        std::cout<<"All Monte Carlo checks passed\n";
        return 0;
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
