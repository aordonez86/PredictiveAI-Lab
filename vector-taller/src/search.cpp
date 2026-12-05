#include <algorithm>
#include <cmath>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <map>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>
using Words = std::map<std::string, double>;

std::string normalize(std::string s) {
    const std::vector<std::pair<std::string, std::string>> accents{
        {"á","a"},{"é","e"},{"í","i"},{"ó","o"},{"ú","u"},{"ü","u"},{"ñ","n"},
        {"Á","a"},{"É","e"},{"Í","i"},{"Ó","o"},{"Ú","u"},{"Ü","u"},{"Ñ","n"}};
    for (const auto& [from,to] : accents)
        for (size_t p = 0; (p = s.find(from,p)) != std::string::npos; p += to.size())
            s.replace(p,from.size(),to);
    for (char& c : s) {
        if (c >= 'A' && c <= 'Z') c += 'a'-'A';
        if (!(c >= 'a' && c <= 'z') && !(c >= '0' && c <= '9')) c = ' ';
    }
    return s;
}
Words tokenize(const std::string& text) {
    std::istringstream stream(normalize(text));
    Words words;
    std::string token;
    while (stream >> token) if (token.size() > 2) ++words[token];
    return words;
}
struct Document { std::string id; Words words; };
class Index {
    std::vector<Document> docs;
    Words idf;
    void weight(Words& words) const {
        double norm = 0;
        for (auto& [word,value] : words) {
            auto it = idf.find(word);
            value = it == idf.end() ? 0 : value * it->second;
            norm += value * value;
        }
        if (norm > 0) for (auto& [word,value] : words) value /= std::sqrt(norm);
    }
public:
    explicit Index(const std::string& path) {
        std::ifstream file(path);
        std::string line;
        if (!std::getline(file,line) || line != "id\ttitle\ttext") throw std::runtime_error("invalid corpus");
        while (std::getline(file,line)) {
            auto pos = line.find('\t');
            if (pos == std::string::npos || line.find('\t',pos+1) == std::string::npos)
                throw std::runtime_error("invalid row");
            auto words = tokenize(line.substr(pos+1));
            for (const auto& [word,count] : words) ++idf[word];
            docs.push_back({line.substr(0,pos),std::move(words)});
        }
        if (docs.empty()) throw std::runtime_error("empty corpus");
        for (auto& [word,df] : idf) df = 1 + std::log((1.0+docs.size())/(1+df));
        for (auto& doc : docs) weight(doc.words);
    }
    std::vector<std::pair<std::string,double>> search(Words query) const {
        weight(query);
        std::vector<std::pair<std::string,double>> results;
        for (const auto& doc : docs) {
            double score = 0;
            for (const auto& [word,value] : query)
                if (auto it = doc.words.find(word); it != doc.words.end()) score += value * it->second;
            if (score > 0) results.emplace_back(doc.id,score);
        }
        std::sort(results.begin(),results.end(),[](const auto& a,const auto& b) {
            return a.second == b.second ? a.first < b.first : a.second > b.second;
        });
        if (results.size() > 3) results.resize(3);
        return results;
    }
};
int main(int argc,char** argv) {
    try {
        if (argc != 4) throw std::runtime_error("usage: vector-search corpus.tsv glossary.tsv query");
        Index index(argv[1]);
        Words query = tokenize(argv[3]);
        if (std::string(argv[2]) != "-") {
            std::ifstream glossary(argv[2]);
            if (!glossary) throw std::runtime_error("cannot open glossary");
            std::string line;
            const Words original = query;
            while (std::getline(glossary,line)) {
                auto pos = line.find('\t');
                if (pos == std::string::npos) throw std::runtime_error("invalid glossary");
                if (original.contains(line.substr(0,pos))) query[line.substr(pos+1)] += 0.8;
            }
        }
        for (const auto& [id,score] : index.search(query))
            std::cout << id << '\t' << std::setprecision(10) << score << '\n';
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
