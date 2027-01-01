// Seven candidates only. Build: c++ -O3 -std=c++17 s7_independent.cpp -o s7_independent
// Run: ./s7_independent > independent.csv
// Independent integer calculation from Kendall distances. No row aggregation.
#include <algorithm>
#include <array>
#include <iostream>
#include <map>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using namespace std;
using Counts = array<int, 7>;
const string target = "ABCDEFG";
const array<string,6> W = {"GFEDCAB","GFEDBCA","GFECDBA","GFDECBA","GEFDCBA","FGEDCBA"};

struct Ranking {
    string name;
    array<int,7> pos{};
    explicit Ranking(string order) : name(order) {
        for(int i=0;i<7;++i) pos[name[i]-'A']=i;
    }
};

// Read b in a's order and count out-of-order pairs.
int distance(const Ranking& a, const Ranking& b) {
    int total=0;
    for(int i=0;i<7;++i)
        for(int j=0;j<i;++j)
            total += b.pos[a.name[i]-'A'] < b.pos[a.name[j]-'A'];
    return total;
}

struct Row {
    Counts weight{};
    int demand;
};

// For each rival t the strict condition is
// sum x_u * [d(t,u) + d(t,s) - d(u,s)] >= d(t,s)+1.
// It follows by expanding the two total costs with B-1 target copies.
const Ranking s(target);
vector<Ranking> rivals;
vector<Row> rows;
long long leaves=0;

void init() {
    string t=target;
    while(next_permutation(t.begin(), t.end())) {
        rivals.emplace_back(t);
        const Ranking& r=rivals.back();
        Row row;
        int d=distance(r,s);
        row.demand=d+1;
        for(int i=0;i<6;++i) {
            Ranking u(W[i]);
            row.weight[i]=distance(r,u)+d-distance(s,u);
        }
        rows.push_back(row);
    }
    if(rows.size()!=5039) throw logic_error("rival count");
}

struct Search {
    Counts best={4,6,7,7,6,4,0}, x{};
    int mass=34;
    vector<int> active;
    vector<int> order;

    explicit Search(const Ranking& v) {
        order.resize(rows.size());
        iota(order.begin(), order.end(), 0);
        // If replacing W_i by v weakly improves every gap, omit W_i.
        // Test this on all rivals, not just on adjacent swaps.
        array<bool,6> needed{};
        int base=distance(s,v);
        for(size_t k=0;k<rows.size();++k) {
            Row& r=rows[k];
            r.weight[6]=distance(rivals[k],v)+r.demand-1-base;
            for(int i=0;i<6;++i) needed[i] |= r.weight[i]>r.weight[6];
        }
        for(int i=0;i<6;++i) if(needed[i]) active.push_back(i);
        // Rows that only one remaining type can satisfy give floor counts.
        for(const Row& r: rows) {
            int sole=-1, positives=0;
            for(int i=0;i<7;++i) if((i==6 || needed[i]) && r.weight[i]>0) {
                sole=i; ++positives;
            }
            if(positives==0) throw logic_error("uncoverable rival");
            if(positives==1)
                x[sole]=max(x[sole], (r.demand+r.weight[sole]-1)/r.weight[sole]);
        }
        int lower=accumulate(x.begin(),x.end(),0);
        enumerate(0,lower);
    }

    void enumerate(size_t depth,int used) {
        if(used>=mass) return;
        if(depth==active.size()) {
            ++leaves;
            // All six W counts fixed. For this tuple compute the least
            // extra count meeting all 5,039 inequalities, or reject it.
            int extra=0;
            for(size_t j=0;j<order.size();++j) {
                const Row& r=rows[order[j]];
                int deficit=r.demand-inner_product(x.begin(),x.end(),r.weight.begin(),0);
                if(deficit<=extra*r.weight[6]) continue;
                if(r.weight[6]==0 || deficit>(mass-1-used)*r.weight[6]) {
                    // Try this blocking row early on subsequent tuples.
                    swap(order[j], order[j/2]);
                    return;
                }
                extra=(deficit+r.weight[6]-1)/r.weight[6];
            }
            mass=used+extra;
            best=x;
            best[6]+=extra;
            return;
        }
        int i=active[depth];
        int floor=x[i];
        for(int more=0;used+more<mass;++more) {
            x[i]=floor+more;
            enumerate(depth+1,used+more);
        }
        x[i]=floor;
    }
};

// Independent explicit weighted costs for the winner and its nearest rival.
void report(const Ranking& v, const Search& solution) {
    const Counts& x=solution.best;
    int mass=accumulate(x.begin(),x.end(),0);
    vector<Ranking> voters;
    for(const auto& w: W) voters.emplace_back(w);
    voters.push_back(v);
    auto cost=[&](const Ranking& t) {
        int score=(mass-1)*distance(t,s);
        for(int i=0;i<7;++i) score+=x[i]*distance(t,voters[i]);
        return score;
    };
    int score=cost(s), gap=100000;
    string closest;
    for(const Ranking& r: rivals) {
        int g=cost(r)-score;
        if(g<gap) { gap=g; closest=r.name; }
    }
    if(mass!=solution.mass || gap<=0) throw logic_error("invalid witness");
    cout<<v.name<<','<<2*mass-1;
    for(int n:x) cout<<','<<n;
    cout<<','<<mass-1<<','<<score<<','<<gap<<','<<closest<<'\n';
}
} // namespace

int main() {
    init();
    cout<<"v,n,x1,x2,x3,x4,x5,x6,xv,target_count,target_cost,gap,rival\n";
    map<int,int> counts;
    int seen=0;
    for(const Ranking& v:rivals) {
        if(v.name=="GFEDCBA" || find(W.begin(),W.end(),v.name)!=W.end()) continue;
        Search solution(v);
        report(v,solution);
        ++counts[2*solution.mass-1];
        ++seen;
    }
    if(seen!=5032) throw logic_error("domain count");
    for(auto [n,count]:counts) cerr<<n<<" "<<count<<'\n';
    cerr<<"domains "<<seen<<", candidate tuples "<<leaves<<'\n';
}
