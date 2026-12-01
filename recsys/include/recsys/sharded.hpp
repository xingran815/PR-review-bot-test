#pragma once

#include <mpi.h>

#include <vector>

#include "recsys/embeddings.hpp"

namespace recsys {

// Scores `query` (length shard.dim()) against every item of a table split
// into equal shards: rank r holds items r*n ... (r+1)*n-1 with n = shard.rows().
// Returns, on every rank, the dot-product score of every item in global order.
// Every rank of `comm` must call it with a shard of the same shape.
std::vector<float> score_all_shards(MPI_Comm comm, const Embeddings& shard,
                                    const float* query);

}  // namespace recsys
