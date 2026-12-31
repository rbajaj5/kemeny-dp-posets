// Uniform weak-order ideals via monotone coupling from the past.
// Each batch uses 64 separate bit lanes. Input comes from graph.py.
#include <algorithm>
#include <array>
#include <stdexcept>
#include <string>
#include <map>
#include <cstdint>
#include <iostream>
#include <random>
#include <vector>
using namespace std;
using U = uint64_t;
struct Site {
    int idx,w;
    vector<int> lower, upper;
};
vector<Site> sites;
int n,N;
U update(const Site& v, const vector<U>& x, U coin) {
    U optional=coin, forced=0;
    for (int j : v.lower) optional &= x[j];
    for (int j : v.upper) forced |= x[j];
    return optional | forced;
}
int batch(mt19937_64& rng, vector<U>& a, vector<U>& b){
    vector<vector<U>> slices;
    for (int target=1;;target*=2) {
        while(int(slices.size())<target) {
            slices.emplace_back(n);
            for(auto& y:slices.back()) y=rng();
        }
        fill(a.begin(),a.end(),0);
        fill(b.begin(),b.end(),~U(0));
        // Prepend older sweeps without replacing the previously generated maps.
        for(int t=target-1;t>=0;t--) {
            for(const auto& v:sites) {
                U y = slices[t][v.idx];
                a[v.idx]=update(v,a,y);
                b[v.idx]=update(v,b,y);
            }
        }
        if (all_of(sites.begin(),sites.end(),[&](const Site& v){return a[v.idx]==b[v.idx];})) return target;
        if (target>=65536) throw runtime_error("coupling horizon too large");
    }
}
#ifndef COUPLING_ONLY
// Odd total. Keep classes j=0,...,8. Store moments in fixed-point.
constexpr int J=8, SCALE=43;
using Wide = unsigned __int128;
array<U,J+1> sums{};
Wide moments[J+1][J+1]{};
map<int,int> horizon, free_count;
string decimal(Wide x) {
    string s;
    do { s.push_back(char('0'+(x%10))); x/=10; } while(x);
    reverse(s.begin(),s.end());
    return s;
}
// Signed-index notation: C_j counts volumes floor(N/2)-j and ceil(N/2)+j.
template<class Int>
void coefficients(const vector<int>& weights,int volume, int total) {
    int m=N/2-volume;
    int top=min(total,m+1+J);
    vector<Int> p(max(0,top)+1);
    if (top>=0 && m-J<=total) {
        p[0]=1;
        int hi=0;
        for(int w:weights) {
            hi=min(hi+w,top);
            for(int j=hi;j>=w;j--) p[j]+=p[j-w];
        }
    }
    array<U,J+1> q;
    for(int j=0;j<=J;j++) {
        Int c=0;
        if (m-j>=0 && m-j<=top) c+=p[m-j];
        if (m+1+j>=0 && m+1+j<=top) c+=p[m+1+j];
        int bits=int(weights.size())-SCALE;
        q[j] = bits>0 ? (Wide(c)>>bits) : (Wide(c)<<(-bits));
        sums[j]+=q[j];
    }
    for(int i=0;i<=J;i++)
        for(int j=i;j<=J;j++) moments[i][j]+=Wide(q[i])*q[j];
}
int main(int argc,char**argv) {
    if(argc!=3) throw runtime_error("usage: ./cftp SEED BATCHES < data");
    ios::sync_with_stdio(false);
    int batches=stoi(argv[2]);
    if(batches<1 || batches>16384) throw runtime_error("expected 1 to 16384 batches");
    if(!(cin>>n>>N) || n<2 || n>720 || n%2 || N%2!=1 || N/2<=J) return 2;
    sites.resize(n);
    for(auto& v:sites){
        int l,h;
        if(!(cin>>v.idx>>v.w>>l>>h) || v.idx<0 || v.idx>=n || v.w<=0 || l<0 || h<0) return 2;
        v.lower.resize(l);
        v.upper.resize(h);
        for(auto& y:v.lower) if(!(cin>>y) || y<0 || y>=n) return 2;
        for(auto& y:v.upper) if(!(cin>>y) || y<0 || y>=n) return 2;
    }
    if(!cin) throw runtime_error("truncated input");
    vector<U>a(n),b(n);
    mt19937_64 rng(stoull(argv[1]));
    for(int i=0;i<batches;i++) {
        ++horizon[batch(rng,a,b)];
        // Even sites are fixed. The last n/2 sites are odd, with no internal edges.
        vector<U> optional(n,0);
        for(int j=n/2;j<n;j++) {
            const auto& v=sites[j];
            optional[j]=update(v,a,~U(0)) ^ update(v,a,0);
        }
        for(int lane=0;lane<64;lane++) {
            U mask=U(1)<<lane;
            int volume=0, total=0;
            vector<int> weights;
            for(int j=0;j<n;j++) {
                const auto& v=sites[j];
                if(optional[j]&mask) {
                    weights.push_back(v.w);
                    total+=v.w;
                } else if(a[v.idx]&mask) volume+=v.w;
            }
            ++free_count[weights.size()];
            if(weights.size()<64) coefficients<uint64_t>(weights,volume,total);
            else if(weights.size()<128) coefficients<unsigned __int128>(weights,volume,total);
            else throw runtime_error("free antichain too wide");
        }
    }
    cout<<"run "<<argv[1]<<' '<<batches*64<<' '<<SCALE<<' '<<J<<' '<<n<<' '<<N<<'\n';
    for(auto [key,count]:horizon) cout<<"horizon "<<key<<' '<<count<<'\n';
    for(auto [key,count]:free_count) cout<<"free "<<key<<' '<<count<<'\n';
    for(int i=0;i<=J;i++) {
        cout<<"row "<<i<<' '<<sums[i];
        for(int j=i;j<=J;j++) cout<<' '<<decimal(moments[i][j]);
        cout<<'\n';
    }
}
#endif
