#include <cmath>
#include <iostream>
#include <string>
#include <vector>

struct Detection {
    int row;
    int column;
    double score;
};

std::vector<Detection> ca_cfar(
    const std::vector<std::vector<double>>& power,
    int training_radius,
    int guard_radius,
    double threshold
) {
    std::vector<Detection> detections;
    const int rows = static_cast<int>(power.size());
    const int columns = static_cast<int>(power.front().size());

    for (int row = training_radius; row < rows - training_radius; ++row) {
        for (int column = training_radius; column < columns - training_radius; ++column) {
            double background_sum = 0.0;
            int background_count = 0;
            for (int dr = -training_radius; dr <= training_radius; ++dr) {
                for (int dc = -training_radius; dc <= training_radius; ++dc) {
                    if (std::abs(dr) <= guard_radius && std::abs(dc) <= guard_radius) {
                        continue;
                    }
                    background_sum += power[row + dr][column + dc];
                    ++background_count;
                }
            }
            const double score = power[row][column] / (background_sum / background_count);
            if (score >= threshold) {
                detections.push_back({row, column, score});
            }
        }
    }
    return detections;
}

int main() {
    std::vector<std::vector<double>> fixture(11, std::vector<double>(11, 1.0));
    fixture[5][5] = 20.0;
    const auto detections = ca_cfar(fixture, 2, 0, 5.0);
    const bool verified = detections.size() == 1 && detections.front().row == 5
        && detections.front().column == 5;

    std::cout << "{\"fixture\":\"synthetic\",\"detected_count\":"
              << detections.size() << ",\"verified\":"
              << (verified ? "true" : "false") << "}\n";
    return verified ? 0 : 1;
}
