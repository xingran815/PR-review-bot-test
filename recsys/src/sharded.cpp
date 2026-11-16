#include "recsys/sharded.hpp"

#include <climits>
#include <stdexcept>

namespace recsys {

std::vector<float> score_all_shards(MPI_Comm comm, const Embeddings& shard,
                                    const float* query) {
    int rank = 0;
    int size = 1;
    MPI_Comm_rank(comm, &rank);
    MPI_Comm_size(comm, &size);

    const std::size_t rows = shard.rows();
    const std::size_t dim = shard.dim();
    if (rows * dim > static_cast<std::size_t>(INT_MAX)) {
        throw std::length_error("score_all_shards: shard too large for one MPI message");
    }
    const int count = static_cast<int>(rows * dim);
    const int right = (rank + 1) % size;
    const int left = (rank + size - 1) % size;

    std::vector<float> scores(rows * static_cast<std::size_t>(size));
    std::vector<float> held = shard.values();
    std::vector<float> incoming(held.size());

    // Step s: score the shard that started on rank (rank - s), then pass it on.
    for (int step = 0; step < size; ++step) {
        const int owner = (rank + size - step) % size;
        for (std::size_t r = 0; r < rows; ++r) {
            scores[static_cast<std::size_t>(owner) * rows + r] =
                dot(query, held.data() + r * dim, dim);
        }
        if (step + 1 < size) {
            MPI_Send(held.data(), count, MPI_FLOAT, right, 0, comm);
            MPI_Recv(incoming.data(), count, MPI_FLOAT, left, 0, comm, MPI_STATUS_IGNORE);
            held.swap(incoming);
            MPI_Barrier(comm);
        }
    }
    return scores;
}

}  // namespace recsys
