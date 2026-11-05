#pragma once

#include <cstddef>
#include <vector>

namespace recsys {

// Row-major matrix of item embeddings: row i is the vector of item i.
class Embeddings {
public:
    Embeddings(std::size_t rows, std::size_t dim);
    Embeddings(std::size_t rows, std::size_t dim, std::vector<float> values);

    std::size_t rows() const { return rows_; }
    std::size_t dim() const { return dim_; }
    const float* row(std::size_t i) const { return values_.data() + i * dim_; }
    float* row(std::size_t i) { return values_.data() + i * dim_; }
    const std::vector<float>& values() const { return values_; }

private:
    std::size_t rows_;
    std::size_t dim_;
    std::vector<float> values_;
};

// Dot product of two vectors of length n.
float dot(const float* a, const float* b, std::size_t n);

// Cosine similarity of two vectors of length n; 0 if either is all zeros.
float cosine(const float* a, const float* b, std::size_t n);

}  // namespace recsys
