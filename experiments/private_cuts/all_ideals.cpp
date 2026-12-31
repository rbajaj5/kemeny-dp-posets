// Exact volume distribution of weak-order ideals on four or five symbols.
// See docs/all-ideals.md. Requires a compiler with unsigned __int128.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

using Mask = std::uint32_t;
using Count = std::uint64_t;
using Total = unsigned __int128;
using Rank = std::vector<std::string>;

// Lexicographic order within each inversion rank.
std::vector<Rank> make_ranks(int n) {
    std::vector<Rank> ranks(n * (n - 1) / 2 + 1);
    std::string p(n, '0');
    std::iota(p.begin(), p.end(), '0');
    do {
        int inv = 0;
        for (int i = 0; i < n; ++i)
            for (int j = 0; j < i; ++j) inv += p[j] > p[i];
        ranks[inv].push_back(p);
    } while (std::next_permutation(p.begin(), p.end()));
    return ranks;
}

// Lower covers swap a descending adjacent pair into ascending order.
// dual=true uses value complementation before taking lower covers.
std::vector<Mask> shadows(const Rank& rank, const Rank& below, bool dual = false) {
    std::vector<Mask> single;
    for (auto p : rank) {
        if (dual)
            for (char& c : p) c = '0' + (p.size() - 1) - (c - '0');
        Mask bits = 0;
        for (std::size_t i = 1; i < p.size(); ++i) {
            if (p[i-1] <= p[i]) continue;
            std::swap(p[i-1], p[i]);
            auto pos = std::lower_bound(below.begin(), below.end(), p);
            if (pos == below.end() || *pos != p) throw std::logic_error("missing cover");
            bits |= Mask{1} << (pos - below.begin());
            std::swap(p[i-1], p[i]);
        }
        single.push_back(bits);
    }
    std::vector<Mask> down(Mask{1} << single.size());
    for (Mask s = 1; s < down.size(); ++s)
        down[s] = down[s & (s - 1)] | single[__builtin_ctz(s)];
    return down;
}

// Row S counts ideals containing S, indexed by weight *omitted*.
// A packed row ends at the weight outside the down-closure of S.
struct Table {
    std::vector<std::size_t> offset{0, 1};
    std::vector<Count> data{1};
    std::size_t length(Mask s) const { return offset[s+1] - offset[s]; }
    const Count* row(Mask s) const { return data.data() + offset[s]; }
};

Table extend(const Table& prev, const std::vector<Mask>& down, int weight) {
    Table next;
    const Mask size = down.size();
    next.offset.resize(size+1);
    for (Mask s = 0; s < size; ++s) {
        int shift = weight * __builtin_popcount((size-1) ^ s);
        next.offset[s+1] = next.offset[s] + shift + prev.length(down[s]);
    }
    next.data.assign(next.offset.back(), 0);
    // Initially the top rank meets the ideal in exactly S.
    for (Mask s = 0; s < size; ++s) {
        Mask d = down[s];
        std::copy_n(prev.row(d), prev.length(d),
                    next.data.data() + next.offset[s+1] - prev.length(d));
    }
    // Superset zeta transform replaces "exactly S" by "contains S".
    for (Mask bit = 1; bit < size; bit <<= 1)
        for (Mask base = 0; base < size; base += 2 * bit)
            for (Mask s = base; s < base + bit; ++s) {
                auto* dst = next.data.data() + next.offset[s];
                const auto* src = next.row(s + bit);
                for (std::size_t i = 0; i < next.length(s + bit); ++i)
                    dst[i] += src[i];
            }
    return next;
}

std::vector<Total> distribution(int n, bool weighted) {
    auto ranks = make_ranks(n);
    int mid = (ranks.size() - 1) / 2;
    Table half; // Empty poset.
    for (int r = 0; r < mid; ++r) {
        auto down = (r == 0) ? std::vector<Mask>{0, 0} : shadows(ranks[r], ranks[r-1]);
        half = extend(half, down, weighted && r <= mid / 2 ? 6 : 1);
    }
    auto lower = shadows(ranks[mid], ranks[mid-1]);
    auto upper = shadows(ranks[mid], ranks[mid-1], true);
    // For both supported orders the middle rank has unit weight.
    std::size_t volume = half.length(0) - 1;
    std::vector<Total> counts(2 * volume + ranks[mid].size() + 1);
    for (Mask s = 0; s < lower.size(); ++s) {
        Mask a = lower[s], b = upper[(upper.size() - 1) ^ s];
        const auto *lo = half.row(a), *hi = half.row(b);
        std::size_t base = volume + __builtin_popcount(s);
        for (std::size_t i = 0; i < half.length(a); ++i)
            for (std::size_t j = 0; j < half.length(b); ++j)
                counts[base - i + j] += Total{lo[i]} * hi[j];
    }
    return counts;
}

std::string decimal(Total x) {
    std::string digits;
    do {
        digits.push_back('0' + x % 10);
        x /= 10;
    } while (x);
    return {digits.rbegin(), digits.rend()};
}

int main(int argc, char** argv) {
    if (argc != 3 || (std::string(argv[1]) != "4" && std::string(argv[1]) != "5")
        || (std::string(argv[2]) != "weighted" && std::string(argv[2]) != "uniform")) {
        std::cerr << "Usage: all_ideals {4|5} {uniform|weighted}\n";
        return 2;
    }
    auto counts = distribution(argv[1][0] - '0', std::string(argv[2]) == "weighted");
    std::cout << "volume,multiplicity\n";
    for (std::size_t i = 0; i < counts.size(); ++i)
        std::cout << i << ',' << decimal(counts[i]) << '\n';
}
