#include <algorithm>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
struct Piece {
    char id;
    bool reversible;
    vector<string> mask;
};
int main(int argc, char**) {
    int width, count;
    if (!(cin >> width >> count) || width < 1 || width > 100 || count < 1 || count > 26) return 1;
    vector<Piece> pieces;
    for (int i = 0; i < count; ++i) {
        int height;
        bool reversible;
        if (!(cin >> height >> reversible) || height < 1 || height > 100) return 1;
        Piece piece{char('A'+i), reversible, {}};
        for (int j = 0; j < height; ++j) {
            string row;
            if (!(cin >> row) || row.size() > size_t(width) || row.find_first_not_of(".#") != string::npos ||
                row.find('#') == string::npos || (j && row.size() != piece.mask.front().size())) return 1;
            piece.mask.push_back(row);
        }
        pieces.push_back(piece);
    }
    if (argc > 1)
        stable_sort(pieces.begin(), pieces.end(), [](const Piece& a, const Piece& b) {
            return a.mask.size() > b.mask.size();
        });
    vector<string> fabric;
    for (auto piece : pieces) {
        int height = piece.mask.size(), span = piece.mask.front().size();
        bool placed = false;
        for (int y = 0; !placed; ++y) {
            if (y + height > int(fabric.size())) fabric.resize(y + height, string(width,'.'));
            for (int turn = 0; turn <= piece.reversible && !placed; ++turn) {
                auto mask = piece.mask;
                if (turn) {
                    reverse(mask.begin(), mask.end());
                    for (auto& row : mask) reverse(row.begin(), row.end());
                }
                for (int x = 0; x + span <= width && !placed; ++x) {
                    bool free = true;
                    for (int j = 0; j < height; ++j)
                        for (int k = 0; k < span; ++k)
                            if (mask[j][k]=='#' && fabric[y+j][x+k]!='.') free = false;
                    if (!free) continue;
                    for (int j = 0; j < height; ++j)
                        for (int k = 0; k < span; ++k)
                            if (mask[j][k]=='#') fabric[y+j][x+k]=piece.id;
                    placed = true;
                }
            }
        }
    }
    for (auto& row : fabric) cout << row << '\n';
}
