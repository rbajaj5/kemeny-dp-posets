// Full weak order. Enumerate each ideal once in a linear extension, with
// an optional cap on the volume. Complementation plus order reversal gives
// a high-volume traversal. Input is produced by graph.py.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>
#include <string>
using namespace std;
using Word = uint64_t;
constexpr int MAXV = 720;
// 2^720 fits in 12 limbs. Only unit increments are needed.
struct Count {
    Word x[12]{};
    void add() {
        for (Word& value : x) if (++value) return;
        throw overflow_error("too many ideals");
    }
    string str() const {
        Count v=*this;
        string s;
        for (;;) {
            unsigned __int128 r=0;
            Word any=0;
            for (int j=11;j>=0;j--) {
                r=(r<<64)+v.x[j];
                v.x[j]=r/10;
                any|=v.x[j];
                r%=10;
            }
            s.push_back(char('0'+r));
            if (!any) break;
        }
        reverse(s.begin(),s.end());
        return s;
    }
};
struct Site {
    int weight=0, remaining=0;
    vector<int> next;
};
Site sites[MAXV];
Word ready[12]{};
int limit,words;
vector<Count> counts;
inline void toggle(int x) {ready[x/64]^=Word(1)<<(x%64);}

void visit(int total,int start) {
    counts[total].add();
    for(int j=start/64;j<words;j++) {
        Word bits=ready[j];
        if(j==start/64) bits&=~Word(0)<<(start%64);
        while(bits) {
            int i=j*64+__builtin_ctzll(bits);
            bits&=bits-1;
            int v=total+sites[i].weight;
            if(v>limit) continue;
            for(int x:sites[i].next) if(!--sites[x].remaining) toggle(x);
            visit(v,i+1);
            for(int x:sites[i].next) if(!sites[x].remaining++) toggle(x);
        }
    }
}

int main(int argc,char**argv) {
    int n,N;
    if(argc!=3 || !(cin>>n>>N) || n<1 || n>MAXV || N<1) return 2;
    limit=stoi(argv[1]);
    if(limit>N || limit<0) throw invalid_argument("expected cap in [0,N]");
    const bool reverse_order=string(argv[2])=="upper";
    if(!reverse_order && string(argv[2])!="lower") return 2;
    vector<vector<int>> up(n),down(n);
    vector<int> weight(n);
    for(int i=0;i<n;i++) {
        int j,l,h;
        cin>>j;
        if(!cin || j<0 || j>=n || weight[j]) return 2;
        cin>>weight[j]>>l>>h;
        if(!cin || l<0 || h<0 || weight[j]<=0) return 2;
        down[j].resize(l);
        up[j].resize(h);
        for(int& x:down[j]) if(!(cin>>x) || x<0 || x>=n) return 2;
        for(int& x:up[j]) if(!(cin>>x) || x<0 || x>=n) return 2;
    }
    if(reverse_order) swap(up,down);
    // Kahn ordering guarantees that every later addition has larger index.
    vector<int> order, left(n), pos(n);
    for(int v=0;v<n;v++) {
        left[v]=int(down[v].size());
        if(!left[v]) order.push_back(v);
    }
    for(int i=0;i<int(order.size());i++) {
        int v=order[i];
        pos[v]=i;
        for(int u:up[v]) if(!--left[u]) order.push_back(u);
    }
    if(int(order.size())!=n) return 2;
    for(int i=0;i<n;i++) {
        int v=order[i];
        sites[i].remaining=down[v].size();
        sites[i].weight=weight[v];
        for(int u:up[v]) sites[i].next.push_back(pos[u]);
        if(!sites[i].remaining) toggle(i);
    }
    words=(n+63)/64;
    counts.resize(limit+1);
    visit(0,0);
    cout<<"volume,multiplicity\n";
    for(int i=0;i<=limit;i++)
        cout<<(reverse_order ? N-i:i)<<','<<counts[i].str()<<'\n';
}
