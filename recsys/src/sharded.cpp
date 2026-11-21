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

    // Step s: start passing the held shard on, score it while it travels,
    // then wait for the shard from the left (it started on rank - s - 1).
    for (int step = 0; step < size; ++step) {
        const bool pass_on = step + 1 < size;
        MPI_Request requests[2];
        if (pass_on) {
            MPI_Irecv(incoming.data(), count, MPI_FLOAT, left, 0, comm, &requests[0]);
            MPI_Isend(held.data(), count, MPI_FLOAT, right, 0, comm, &requests[1]);
        }
        const int owner = (rank + size - step) % size;
        for (std::size_t r = 0; r < rows; ++r) {
            scores[static_cast<std::size_t>(owner) * rows + r] =
                dot(query, held.data() + r * dim, dim);
        }
        if (pass_on) {
            MPI_Waitall(2, requests, MPI_STATUSES_IGNORE);
            held.swap(incoming);
        }
    }
    return scores;
}

}  // namespace recsys
