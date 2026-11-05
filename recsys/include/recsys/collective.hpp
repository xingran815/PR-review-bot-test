#pragma once

#include <mpi.h>

#include <vector>

namespace recsys {

// Replaces `values` on every rank of `comm` by the element-wise mean over all
// ranks. Every rank must pass a vector of the same length.
void average_across_ranks(MPI_Comm comm, std::vector<float>& values);

}  // namespace recsys
