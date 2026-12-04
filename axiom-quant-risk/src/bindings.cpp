#include "axiom/finance.hpp"
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

namespace py=pybind11;
using namespace axiom;
PYBIND11_MODULE(axiom_native,m){
    m.doc()="AXIOM synthetic quantitative engine";
    py::class_<Market>(m,"Market").def(py::init<double,double,double,double>());
    py::class_<Option>(m,"Option").def(py::init<double,double,double,double,double>());
    py::class_<Estimate>(m,"Estimate")
      .def_readonly("mean",&Estimate::mean).def_readonly("se",&Estimate::standard_error)
      .def_readonly("ci_low",&Estimate::ci_low).def_readonly("ci_high",&Estimate::ci_high)
      .def_readonly("paths",&Estimate::paths).def_readonly("independent_units",&Estimate::independent_units);
    py::class_<Prices>(m,"Prices").def_readonly("call",&Prices::call).def_readonly("put",&Prices::put);
    py::class_<Risk>(m,"Risk").def_readonly("mean_return",&Risk::mean_return).def_readonly("var",&Risk::var).def_readonly("cvar",&Risk::cvar);
    m.def("black_scholes",&black_scholes);
    m.def("sample",[](const Market& x,const std::vector<double>& z,bool paired){py::gil_scoped_release release;return sample(x,z,paired);});
    m.def("parallel_sample",[](const Market& x,const std::vector<double>& z,bool paired,unsigned threads){py::gil_scoped_release release;return parallel_sample(x,z,paired,threads);});
    m.def("option_mc",[](const Option& x,const std::vector<double>& z,bool call,bool paired){py::gil_scoped_release release;return option_mc(x,z,call,paired);});
    m.def("returns",&returns,py::call_guard<py::gil_scoped_release>());
    m.def("risk",[](const std::vector<Vector>& r,const Vector& w,double a){py::gil_scoped_release release;return risk(r,w,a);});
    m.def("min_cvar",[](const std::vector<Vector>& r,double a,double floor){py::gil_scoped_release release;return min_cvar(r,a,floor);});
}
