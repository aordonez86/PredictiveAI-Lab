#include <algorithm>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;

struct Shape { vector<string> rows; };
struct Piece { char id; vector<Shape> variants; int area; };
struct Placement { int y; vector<uint16_t> masks; const Shape* shape; int x; };

static Shape rotate180(Shape shape) {
    reverse(shape.rows.begin(), shape.rows.end());
    for (auto& row : shape.rows) reverse(row.begin(), row.end());
    return shape;
}
static bool same(const Shape& a, const Shape& b) { return a.rows == b.rows; }

class Solver {
    int width, height;
    const vector<Piece>& pieces;
    vector<int> order;
    vector<vector<Placement>> options;
    vector<uint16_t> board;
    vector<int> choice;
public:
    uint64_t nodes = 0;
    Solver(int w, int h, const vector<Piece>& p): width(w), height(h), pieces(p), board(h,0), choice(p.size(),-1) {
        order.resize(p.size()); iota(order.begin(),order.end(),0); options.resize(p.size());
        for (int i=0;i<int(p.size());++i) for (const auto& shape:p[i].variants) {
            int ph=shape.rows.size(), pw=shape.rows.front().size();
            for (int y=0;y+ph<=height;++y) for(int x=0;x+pw<=width;++x) {
                vector<uint16_t> masks(ph,0);
                for(int r=0;r<ph;++r) for(int c=0;c<pw;++c) if(shape.rows[r][c]=='#') masks[r]|=uint16_t(1u<<(x+c));
                options[i].push_back({y,masks,&shape,x});
            }
        }
        stable_sort(order.begin(),order.end(),[&](int a,int b){return options[a].size()<options[b].size();});
    }
    bool search(int depth=0) {
        ++nodes;
        if(depth==int(order.size())) return true;
        int piece=order[depth];
        for(int index=0;index<int(options[piece].size());++index){const auto& placement=options[piece][index];bool free=true;
            for(int r=0;r<int(placement.masks.size());++r) if(board[placement.y+r]&placement.masks[r]){free=false;break;}
            if(!free)continue;
            for(int r=0;r<int(placement.masks.size());++r) board[placement.y+r]|=placement.masks[r];
            choice[piece]=index;
            if(search(depth+1))return true;
            for(int r=0;r<int(placement.masks.size());++r) board[placement.y+r]^=placement.masks[r];
            choice[piece]=-1;
        }
        return false;
    }
    vector<string> grid() const {
        vector<string> result(height,string(width,'.'));
        for(int p=0;p<int(pieces.size());++p){const auto& placement=options[p][choice[p]];const auto& shape=*placement.shape;
            for(int r=0;r<int(shape.rows.size());++r)for(int c=0;c<int(shape.rows[r].size());++c)if(shape.rows[r][c]=='#')result[placement.y+r][placement.x+c]=pieces[p].id;}
        return result;
    }
};

int main() {
    int width,count;if(!(cin>>width>>count)||width<1||width>16||count<1||count>10)return 2;
    const string labels="ABCDEFGHIJKLMNOPQRSTUVWXYZ";vector<Piece> pieces;int area=0,upper=0;
    for(int i=0;i<count;++i){int height,reversible;if(!(cin>>height>>reversible)||height<1||reversible<0||reversible>1)return 2;Shape shape;
        for(int r=0;r<height;++r){string row;if(!(cin>>row)||row.empty()||row.size()>size_t(width)||row.find_first_not_of(".#")!=string::npos||row.find('#')==string::npos||(r&&row.size()!=shape.rows.front().size()))return 2;shape.rows.push_back(row);}
        int filled=0;for(auto& row:shape.rows)filled+=count_if(row.begin(),row.end(),[](char c){return c=='#';});Piece piece{labels[i],{shape},filled};auto rotated=rotate180(shape);if(reversible&&!same(shape,rotated))piece.variants.push_back(rotated);pieces.push_back(piece);area+=filled;upper+=height;}
    int lower=(area+width-1)/width;uint64_t total_nodes=0;
    for(int height=lower;height<=upper;++height){Solver solver(width,height,pieces);if(solver.search()){total_nodes+=solver.nodes;cerr<<"rows="<<height<<" area="<<area<<" lower_bound="<<lower<<" nodes="<<total_nodes<<'\n';for(auto& row:solver.grid())cout<<row<<'\n';return 0;}total_nodes+=solver.nodes;}
    return 3;
}
