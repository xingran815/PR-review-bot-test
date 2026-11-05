#include "recsys/embeddings.hpp"

#include <cmath>
#include <numeric>
#include <stdexcept>
#include <utility>

namespace recsys {

Embeddings::Embeddings(std::size_t rows, std::size_t dim)
    : rows_(rows), dim_(dim), values_(rows * dim, 0.0f) {}

Embeddings::Embeddings(std::size_t rows, std::size_t dim, std::vector<float> values)
    : rows_(rows), dim_(dim), values_(std::move(values)) {
    if (values_.size() != rows_ * dim_) {
        throw std::invalid_argument("Embeddings: values.size() != rows * dim");
    }
}

float dot(const float* a, const float* b, std::size_t n) {
    return std::inner_product(a, a + n, b, 0.0f);
}

float cosine(const float* a, const float* b, std::size_t n) {
    const float norms = std::sqrt(dot(a, a, n)) * std::sqrt(dot(b, b, n));
    return norms == 0.0f ? 0.0f : dot(a, b, n) / norms;
}

}  // namespace recsys
