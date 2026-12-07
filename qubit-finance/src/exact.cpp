#include <bit>
#include <cmath>
#include <iomanip>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <vector>

int main() {
    try {
        int n,k;
        if (!(std::cin>>n>>k) || n<2 || n>16 || k<1 || k>=n)
            throw std::runtime_error("Invalid dimensions");
        std::vector<double> mu(n),cov(n*n);
        for (double& value:mu)
            if (!(std::cin>>value) || !std::isfinite(value)) throw std::runtime_error("Invalid return");
        for (double& value:cov)
            if (!(std::cin>>value) || !std::isfinite(value)) throw std::runtime_error("Invalid covariance");
        for(int i=0;i<n;++i)
            for(int j=0;j<n;++j)
                if(std::abs(cov[i*n+j]-cov[j*n+i])>1e-12)throw std::runtime_error("Asymmetric covariance");
        std::string extra;
        if(std::cin>>extra)throw std::runtime_error("Unexpected trailing data");
        double best=std::numeric_limits<double>::infinity();
        unsigned choice=0;
        for (unsigned mask=0;mask<(1u<<n);++mask) {
            if(std::popcount(mask)!=k)continue;
            double ret=0,var=0;
            for(int i=0;i<n;++i)if(mask&(1u<<i)){
                ret+=mu[i];
                for(int j=0;j<n;++j)if(mask&(1u<<j))var+=cov[i*n+j];
            }
            double cost=2*var/(k*k)-ret/k;
            if(!std::isfinite(cost))throw std::runtime_error("Nonfinite cost");
            if(cost<best){best=cost;choice=mask;}
        }
        std::cout<<choice<<" "<<std::setprecision(17)<<best<<"\n";
    }catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}
