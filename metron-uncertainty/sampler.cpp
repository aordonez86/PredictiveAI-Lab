#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>

int main(int argc, char** argv) {
    if (argc != 3) return 2;
    const auto seed = static_cast<std::uint32_t>(std::stoul(argv[1]));
    const auto count = std::stoul(argv[2]);
    if (count == 0 || count > 1000000) return 2;
    std::mt19937 rng(seed);
    auto uniform = [&]() { return (static_cast<double>(rng()) + 0.5) / 4294967296.0; };
    std::cout << std::setprecision(17);
    for (unsigned long i = 0; i < count; ++i) {
        const double radius = std::sqrt(-2.0 * std::log(uniform()));
        const double angle = 6.2831853071795864769 * uniform();
        const double z = radius * std::cos(angle);
        const double w = radius * std::sin(angle);
        const double x = 10.0 + 2.0 * z;
        const double y = 5.0 + 1.5 * (0.7 * z + std::sqrt(0.51) * w);
        std::cout << x + 0.2*y << ',' << x*y << ',' << z*z << '\n';
    }
}
