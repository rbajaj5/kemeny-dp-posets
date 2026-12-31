// Independent antichain count via branching in the comparability graph.
// g++ -std=c++17 -O3 count_check.cpp -o count_check
#include <algorithm>
#include <iostream>
#include <vector>
#include <cstdint>
using Bits = unsigned __int128;
using Count = std::uint64_t;
Bits adjacent[120];
int first(Bits s) {
    auto lo = static_cast<std::uint64_t>(s);
    return lo ? __builtin_ctzll(lo) : 64+__builtin_ctzll(static_cast<std::uint64_t>(s>>64));
}
int card(Bits s) {
    return __builtin_popcountll(s)+__builtin_popcountll(s>>64);
}
Count independent(Bits s) {
    if (!s) return 1;
    Bits component = s & -s, todo = component;
    int pivot=first(s), degree=-1;
    while(todo) {
        int i=first(todo);
        todo &= todo-1;
        Bits edges = adjacent[i] & s;
        if (card(edges)>degree) {
            degree=card(edges);
            pivot=i;
        }
        todo |= edges & ~component;
        component |= edges;
    }
    if(component!=s) return independent(component)*independent(s^component);
    Bits rest = s ^ (Bits(1)<<pivot);
    return independent(rest) + independent(rest & ~adjacent[pivot]);
}
int main() {
    std::vector<int> inv;
    std::vector<int> p{0,1,2,3,4};
    do {
        int mask=0;
        for(int i=0;i<5;++i) for(int j=i+1;j<5;++j)
            mask=2*mask+(p[i]>p[j]);
        inv.push_back(mask);
    } while(std::next_permutation(p.begin(),p.end()));
    for(int i=0;i<120;++i) for(int j=0;j<120;++j) {
        int both=inv[i]&inv[j];
        if(i!=j && (inv[i]==both || inv[j]==both)) adjacent[i] |= Bits(1)<<j;
    }
    std::cout << independent((Bits(1)<<120)-1) << '\n';
}
