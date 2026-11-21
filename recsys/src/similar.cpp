#include "recsys/similar.hpp"

#include <algorithm>
#include <stdexcept>
#include <utility>

namespace recsys {

std::vector<std::size_t> top_k_similar(const Embeddings& embeddings, std::size_t item,
                                       std::size_t k) {
    const std::size_t n = embeddings.rows();
    if (item >= n) {
        throw std::out_of_range("top_k_similar: item out of range");
    }
    k = std::min(k, n - 1);
    if (k == 0) {
        return {};
    }

    std::vector<std::pair<float, std::size_t>> scored;
    scored.reserve(n - 1);
    const float* query = embeddings.row(item);
    for (std::size_t i = 0; i < n; ++i) {
        if (i != item) {
            scored.emplace_back(cosine(query, embeddings.row(i), embeddings.dim()), i);
        }
    }

    // Best first; equal scores keep the lower id first.
    const auto better = [](const auto& a, const auto& b) {
        return a.first > b.first || (a.first == b.first && a.second < b.second);
    };
    std::partial_sort(scored.begin(), scored.begin() + static_cast<std::ptrdiff_t>(k),
                      scored.end(), better);

    std::vector<std::size_t> result(k);
    std::transform(scored.begin(), scored.begin() + static_cast<std::ptrdiff_t>(k),
                   result.begin(), [](const auto& entry) { return entry.second; });
    return result;
}

}  // namespace recsys
