#include <algorithm>
#include <charconv>
#include <fstream>
#include <iostream>
#include <numeric>
#include <random>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>

struct Operation { int machine, duration; };
struct Event { int job, step, machine, start, end; };
using Jobs = std::vector<std::vector<Operation>>;
using Chromosome = std::vector<int>;
struct Schedule { int makespan = 0; std::vector<Event> events; };

Jobs read_jobs(const std::string& path, int& machines) {
    std::ifstream input(path);
    int jobs;
    if (!(input >> jobs >> machines) || jobs < 1 || jobs > 100 ||
        machines < 1 || machines > 100 || jobs * machines > 1000)
        throw std::runtime_error("invalid instance size");
    Jobs result(jobs);
    for (auto& job : result) {
        std::vector<bool> seen(machines);
        for (int step = 0; step < machines; ++step) {
            Operation op{};
            if (!(input >> op.machine >> op.duration) || op.machine < 0 ||
                op.machine >= machines || op.duration < 1 || op.duration > 100000 ||
                seen[op.machine]) throw std::runtime_error("invalid operation");
            seen[op.machine] = true;
            job.push_back(op);
        }
    }
    std::string extra;
    if (input >> extra) throw std::runtime_error("unexpected trailing data");
    return result;
}

Schedule decode(const Jobs& jobs, int machines, const Chromosome& genes) {
    std::vector<int> next(jobs.size()), ready(jobs.size());
    std::vector<std::vector<Event>> calendars(machines);
    Schedule result;
    for (const int j : genes) {
        if (j < 0 || j >= static_cast<int>(jobs.size()) ||
            next[j] >= static_cast<int>(jobs[j].size()))
            throw std::runtime_error("invalid chromosome");
        const int step = next[j]++;
        const auto [machine, duration] = jobs[j][step];
        auto& calendar = calendars[machine];
        int start = ready[j];
        auto pos = calendar.begin();
        for (; pos != calendar.end(); ++pos) {
            if (start + duration <= pos->start) break;
            start = std::max(start, pos->end);
        }
        Event event{j, step, machine, start, start + duration};
        calendar.insert(pos, event);
        ready[j] = event.end;
        result.makespan = std::max(result.makespan, event.end);
        result.events.push_back(event);
    }
    for (size_t j = 0; j < jobs.size(); ++j)
        if (next[j] != static_cast<int>(jobs[j].size()))
            throw std::runtime_error("incomplete chromosome");
    return result;
}

Chromosome ordered(const Jobs& jobs) {
    Chromosome genes;
    for (size_t j = 0; j < jobs.size(); ++j)
        genes.insert(genes.end(), jobs[j].size(), static_cast<int>(j));
    return genes;
}

Chromosome shortest(const Jobs& jobs) {
    Chromosome genes;
    std::vector<size_t> next(jobs.size());
    while (true) {
        int best = -1;
        for (size_t j = 0; j < jobs.size(); ++j) {
            if (next[j] == jobs[j].size()) continue;
            if (best < 0 || jobs[j][next[j]].duration < jobs[best][next[best]].duration)
                best = static_cast<int>(j);
        }
        if (best < 0) return genes;
        genes.push_back(best);
        ++next[best];
    }
}

Chromosome crossover(const Chromosome& a, const Chromosome& b, size_t jobs,
                     std::mt19937& rng) {
    std::vector<bool> selected(jobs);
    for (size_t j = 0; j < jobs; ++j) selected[j] = (rng() % 2 == 0);
    Chromosome child(a.size(), -1);
    for (size_t i = 0; i < a.size(); ++i)
        if (selected[a[i]]) child[i] = a[i];
    auto pos = child.begin();
    for (int gene : b) {
        if (selected[gene]) continue;
        pos = std::find(pos, child.end(), -1);
        *pos++ = gene;
    }
    return child;
}

struct Candidate { int score; Chromosome genes; };
Schedule genetic(const Jobs& jobs, int machines, unsigned seed, int generations) {
    std::mt19937 rng(seed);
    constexpr size_t population_size = 48;
    auto initial = ordered(jobs);
    std::vector<Candidate> population;
    auto add = [&](Chromosome genes) {
        population.push_back({decode(jobs, machines, genes).makespan, std::move(genes)});
    };
    add(initial);
    add(shortest(jobs));
    while (population.size() < population_size) {
        std::shuffle(initial.begin(), initial.end(), rng);
        add(initial);
    }
    auto sort_population = [&] {
        std::sort(population.begin(), population.end(), [](const auto& a, const auto& b) {
            return std::tie(a.score,a.genes) < std::tie(b.score,b.genes);
        });
    };
    for (int generation = 0; generation < generations; ++generation) {
        sort_population();
        std::vector<Candidate> next{population[0], population[1]};
        auto parent = [&]() -> const Chromosome& {
            size_t index = rng() % population_size;
            for (int i = 0; i < 2; ++i) index = std::min(index, rng() % population_size);
            return population[index].genes;
        };
        while (next.size() < population_size) {
            const auto& first = parent();
            const auto& second = parent();
            auto child = crossover(first, second, jobs.size(), rng);
            if (rng() % 100 < 35) {
                const size_t a = rng() % child.size(), b = rng() % child.size();
                std::swap(child[a], child[b]);
            }
            next.push_back({decode(jobs, machines, child).makespan, std::move(child)});
        }
        population = std::move(next);
    }
    sort_population();
    return decode(jobs, machines, population.front().genes);
}

void emit(const Schedule& schedule) {
    std::cout << "{\"makespan\":" << schedule.makespan << ",\"events\":[";
    bool first = true;
    for (auto e : schedule.events) {
        if (!first) std::cout << ',';
        first = false;
        std::cout << "{\"job\":" << e.job << ",\"step\":" << e.step
                  << ",\"machine\":" << e.machine << ",\"start\":" << e.start
                  << ",\"end\":" << e.end << '}';
    }
    std::cout << "]}\n";
}

unsigned parse_unsigned(const std::string& text) {
    unsigned value = 0;
    const auto [end, error] = std::from_chars(text.data(), text.data()+text.size(), value);
    if (error != std::errc{} || end != text.data()+text.size())
        throw std::runtime_error("invalid numeric argument");
    return value;
}
int main(int argc, char** argv) {
    try {
        if (argc != 5) throw std::runtime_error("usage: chronos instance algorithm seed generations");
        int machines;
        const auto jobs = read_jobs(argv[1], machines);
        const std::string algorithm = argv[2];
        const auto seed = parse_unsigned(argv[3]);
        const auto generations = parse_unsigned(argv[4]);
        if (generations > 2000)
            throw std::runtime_error("invalid search budget");
        if (algorithm == "ordered") emit(decode(jobs, machines, ordered(jobs)));
        else if (algorithm == "shortest") emit(decode(jobs, machines, shortest(jobs)));
        else if (algorithm == "genetic") emit(genetic(jobs, machines, seed, static_cast<int>(generations)));
        else throw std::runtime_error("unknown algorithm");
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
