#include <algorithm>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
using namespace std;
struct Piece { char id; bool reversible; vector<string> mask; };
struct Layout { vector<string> fabric; vector<int> order; };
static Layout place(const vector<Piece>& pieces, const vector<int>& order, int width) {
    vector<string> fabric;
    for (int index : order) {
        const auto& piece = pieces.at(index); int height=piece.mask.size(), span=piece.mask.front().size(); bool placed=false;
        for (int y=0; !placed; ++y) {
            if (y+height>int(fabric.size())) fabric.resize(y+height,string(width,'.'));
            for (int turn=0; turn<=int(piece.reversible) && !placed; ++turn) {
                auto mask=piece.mask; if(turn){reverse(mask.begin(),mask.end());for(auto& row:mask)reverse(row.begin(),row.end());}
                for(int x=0;x+span<=width && !placed;++x){bool free=true;
                    for(int j=0;j<height;++j)for(int k=0;k<span;++k)if(mask[j][k]=='#'&&fabric[y+j][x+k]!='.')free=false;
                    if(!free)continue;
                    for(int j=0;j<height;++j)for(int k=0;k<span;++k)if(mask[j][k]=='#')fabric[y+j][x+k]=piece.id;
                    placed=true;
                }
            }
        }
    }
    while(!fabric.empty()&&fabric.back().find_first_not_of('.')==string::npos)fabric.pop_back();
    return {fabric,order};
}
int main(int argc,char** argv) try {
    string strategy=argc>1?argv[1]:"input"; int width,count;
    if(!(cin>>width>>count)||width<1||width>200||count<1||count>62)return 2;
    const string labels="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"; vector<Piece> pieces;
    for(int i=0;i<count;++i){int height,reversible;if(!(cin>>height>>reversible)||height<1||height>200||reversible<0||reversible>1)return 2;
        Piece piece{labels.at(i),bool(reversible),{}};
        for(int row=0;row<height;++row){string cells;if(!(cin>>cells)||cells.empty()||cells.size()>size_t(width)||cells.find_first_not_of(".#")!=string::npos||cells.find('#')==string::npos||(row&&cells.size()!=piece.mask.front().size()))return 2;piece.mask.push_back(cells);}pieces.push_back(piece);}
    vector<int> order(count);iota(order.begin(),order.end(),0);
    auto area=[&](int i){int n=0;for(auto& r:pieces[i].mask)n+=count_if(r.begin(),r.end(),[](char c){return c=='#';});return n;};
    auto sort_by=[&](auto score){stable_sort(order.begin(),order.end(),[&](int a,int b){return score(a)>score(b);});};
    if(strategy=="height")sort_by([&](int i){return int(pieces[i].mask.size());});
    else if(strategy=="area")sort_by(area);
    else if(strategy=="span")sort_by([&](int i){return int(pieces[i].mask.size()*pieces[i].mask.front().size());});
    else if(strategy!="input"&&strategy!="local")return 2;
    if(strategy=="local"){sort_by(area);auto best=place(pieces,order,width);bool improved=true;
        for(int pass=0;pass<count&&improved;++pass){improved=false;for(int i=0;i+1<count;++i){swap(order[i],order[i+1]);auto candidate=place(pieces,order,width);if(candidate.fabric.size()<best.fabric.size()){best=candidate;improved=true;}else swap(order[i],order[i+1]);}}order=best.order;}
    auto layout=place(pieces,order,width);int occupied=0;for(int i=0;i<count;++i)occupied+=area(i);
    cerr<<"rows="<<layout.fabric.size()<<" area="<<occupied<<" lower_bound="<<(occupied+width-1)/width<<'\n';
    for(auto& row:layout.fabric)cout<<row<<'\n';
} catch(const exception&){return 2;}
