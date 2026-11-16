#include "recsys/similar.hpp"

#include <cmath>
#include <stdexcept>
#include <utility>

namespace recsys {

std::vector<std::size_t> top_k_similar(Embeddings embeddings, std::size_t item,
                                       std::size_t k) {
    const std::size_t n = embeddings.rows();
    const std::size_t dim = embeddings.dim();
    if (item >= n) {
        throw std::out_of_range("top_k_similar: item out of range");
    }

    float* scores = new float[n];
    std::size_t* ids = new std::size_t[n];
    const float* query = embeddings.row(item);
    for (std::size_t i = 0; i < n; ++i) {
        const float* other = embeddings.row(i);
        float num = 0.0f;
        float norm_query = 0.0f;
        float norm_other = 0.0f;
        for (std::size_t j = 0; j < dim; ++j) {
            num += query[j] * other[j];
            norm_query += query[j] * query[j];
            norm_other += other[j] * other[j];
        }
        const float norms = std::sqrt(norm_query) * std::sqrt(norm_other);
        scores[i] = norms == 0.0f ? 0.0f : num / norms;
        ids[i] = i;
    }
    if (k == 0) {
        return {};
    }

    // Best first; equal scores keep the lower id first.
    for (std::size_t a = 0; a < n; ++a) {
        for (std::size_t b = 0; b + 1 < n - a; ++b) {
            const bool out_of_order = scores[b] < scores[b + 1] ||
                                      (scores[b] == scores[b + 1] && ids[b] > ids[b + 1]);
            if (out_of_order) {
                std::swap(scores[b], scores[b + 1]);
                std::swap(ids[b], ids[b + 1]);
            }
        }
    }

    std::vector<std::size_t> result;
    for (std::size_t i = 0; i < n && result.size() < k; ++i) {
        if (ids[i] != item) {
            result.push_back(ids[i]);
        }
    }
    delete[] scores;
    delete[] ids;
    return result;
}

}  // namespace recsys
