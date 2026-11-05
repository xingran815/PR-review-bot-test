#include <mpi.h>

#include <vector>

#include "check.hpp"
#include "recsys/collective.hpp"

int main(int argc, char** argv) {
    MPI_Init(&argc, &argv);
    int rank = 0;
    int size = 0;
    MPI_Comm_rank(MPI_COMM_WORLD, &rank);
    MPI_Comm_size(MPI_COMM_WORLD, &size);

    std::vector<float> values{static_cast<float>(rank), 2.0f * static_cast<float>(rank), 1.0f};
    recsys::average_across_ranks(MPI_COMM_WORLD, values);

    const float mean_rank = static_cast<float>(size - 1) / 2.0f;
    CHECK_NEAR(values[0], mean_rank);
    CHECK_NEAR(values[1], 2.0f * mean_rank);
    CHECK_NEAR(values[2], 1.0f);

    MPI_Finalize();
    return 0;
}
