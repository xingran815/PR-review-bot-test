#include "recsys/collective.hpp"

#include <climits>
#include <stdexcept>

namespace recsys {

void average_across_ranks(MPI_Comm comm, std::vector<float>& values) {
    if (values.size() > static_cast<std::size_t>(INT_MAX)) {
        throw std::length_error("average_across_ranks: vector too long for one MPI call");
    }
    int size = 1;
    MPI_Comm_size(comm, &size);
    MPI_Allreduce(MPI_IN_PLACE, values.data(), static_cast<int>(values.size()), MPI_FLOAT,
                  MPI_SUM, comm);
    const float scale = 1.0f / static_cast<float>(size);
    for (float& v : values) {
        v *= scale;
    }
}

}  // namespace recsys
