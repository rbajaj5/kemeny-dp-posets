// Estimate the total number of ideals on increasing rank windows.
#define COUPLING_ONLY
#include "cftp.cpp"
int main(int argc,char**argv) {
    if(argc!=5) throw runtime_error("usage: growth SEED BATCHES FIRST LAST");
    int batches=stoi(argv[2]), first=stoi(argv[3]), last=stoi(argv[4]);
    if(!(cin>>n>>N) || n!=720 || batches<1 || batches>65536) return 2;
    vector<Site> all(n);
    vector<int> rank(n,-1);
    for(auto& v:all) {
        int l,h;
        if(!(cin>>v.idx>>v.w>>l>>h) || v.idx<0 || v.idx>=n || l<0 || h<0) return 2;
        v.lower.resize(l);v.upper.resize(h);
        for(auto& i:v.lower) if(!(cin>>i) || i<0 || i>=n) return 2;
        for(auto& i:v.upper) if(!(cin>>i) || i<0 || i>=n) return 2;
    }
    if(!cin)return 2;
    // Distances from the minimum, independent of input order.
    for(int pass=0;pass<16;pass++)
        for(const auto& v:all) {
            if(v.lower.empty()) rank[v.idx]=0;
            else if(rank[v.lower[0]]>=0) rank[v.idx]=rank[v.lower[0]]+1;
        }
    vector<bool> active(n,false);
    vector<int> add;
    for(int i=0;i<n;i++) active[i]=(rank[i]==7 || rank[i]==8);
    for(int r=6;r>=0;r--)
        for(int i=0;i<n;i++) if(rank[i]==r || rank[i]==15-r) add.push_back(i);
    if(add.size()!=518 || first<0 || last>518 || last<=first) return 2;
    vector<U> a(n),b(n);
    for(int step=0;step<last;step++) {
        int x=add[step];
        if(step>=first) {
            vector<int> check;
            sites.clear();
            for(const auto& v:all) {
                if(v.idx==x) check=rank[x]<7?v.upper:v.lower;
                if(!active[v.idx]) continue;
                Site s{v.idx,v.w,{},{}};
                for(int z:v.lower) if(active[z]) s.lower.push_back(z);
                for(int z:v.upper) if(active[z]) s.upper.push_back(z);
                sites.push_back(s);
            }
            for(int z:check) if(!active[z]) return 2;
            if(check.empty() || sites.size()!=size_t(202+step))return 2;
            mt19937_64 rng(stoull(argv[1])+step);
            int hits=0, horizon_max=0;
            for(int block=0;block<batches;block++) {
                int hor=batch(rng,a,b);
                horizon_max=max(horizon_max,hor);
                U two=~U(0);
                for(int z:check) two &= (rank[x]<7 ? ~a[z] : a[z]);
                hits+=__builtin_popcountll(two);
            }
            cout<<step<<','<<x<<','<<rank[x]<<','<<64*batches<<','<<hits<<','<<horizon_max<<'\n';
        }
        active[x]=true;
    }
}
