#include <mpi.h>

#include <cstddef>
#include <vector>

#include "check.hpp"
#include "recsys/sharded.hpp"

namespace {

// Item i of the global table has component j equal to i + j / 10.
float value(std::size_t item, std::size_t j) {
    return static_cast<float>(item) + static_cast<float>(j) / 10.0f;
}

}  // namespace

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    int rank = 0;
    int size = 0;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    const std::size_t rows = 2;
    const std::size_t dim = 4;
    std::vector<float> values(rows * dim);
    for (std::size_t r = 0; r < rows; ++r) {
        for (std::size_t j = 0; j < dim; ++j) {
            values[r * dim + j] = value(static_cast<std::size_t>(rank) * rows + r, j);
        }
    }
    const recsys::Embeddings shard(rows, dim, values);
    const std::vector<float> query{1.0f, 0.0f, 2.0f, -1.0f};

    const std::vector<float> scores = recsys::score_all_shards(MPI_COMM_WORLD, shard, query.data());

    CHECK(scores.size() == rows * static_cast<std::size_t>(size));
    for (std::size_t item = 0; item < scores.size(); ++item) {
        float expected = 0.0f;
        for (std::size_t j = 0; j < dim; ++j) {
            expected += query[j] * value(item, j);
        }
        CHECK_NEAR(scores[item], expected);
    }

    MPI_Finalize();
    return 0;
}
