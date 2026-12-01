#pragma once

#include <cstddef>
#include <vector>

#include "recsys/embeddings.hpp"

namespace recsys {

// The k items most similar to `item` by cosine similarity, most similar first,
// without `item` itself. Ties go to the lower item id.
std::vector<std::size_t> top_k_similar(const Embeddings& embeddings, std::size_t item,
                                       std::size_t k);

}  // namespace recsys
