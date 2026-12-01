#include <cstddef>
#include <stdexcept>
#include <vector>

#include "check.hpp"
#include "recsys/similar.hpp"

int main() {
    using recsys::Embeddings;

    // Items 0..4 in 2-D: 1 and 2 point the same way as 0, 3 is orthogonal.
    const Embeddings e(5, 2,
                       {1.0f, 0.0f,    // 0
                        2.0f, 0.0f,    // 1: same direction as 0
                        3.0f, 0.1f,    // 2: almost the same direction
                        0.0f, 1.0f,    // 3: orthogonal
                        -1.0f, 0.0f});  // 4: opposite

    CHECK((recsys::top_k_similar(e, 0, 2) == std::vector<std::size_t>{1, 2}));
    CHECK((recsys::top_k_similar(e, 0, 10) == std::vector<std::size_t>{1, 2, 3, 4}));
    CHECK(recsys::top_k_similar(e, 3, 0).empty());

    bool threw = false;
    try {
        recsys::top_k_similar(e, 5, 1);
    } catch (const std::out_of_range&) {
        threw = true;
    }
    CHECK(threw);
    return 0;
}
