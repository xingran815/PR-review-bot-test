#include <stdexcept>
#include <vector>

#include "check.hpp"
#include "recsys/embeddings.hpp"

int main() {
    using recsys::Embeddings;

    Embeddings e(3, 2, {1.0f, 0.0f, 0.0f, 2.0f, 3.0f, 4.0f});
    CHECK(e.rows() == 3 && e.dim() == 2);
    CHECK_NEAR(recsys::dot(e.row(2), e.row(2), 2), 25.0f);
    CHECK_NEAR(recsys::cosine(e.row(0), e.row(1), 2), 0.0f);
    CHECK_NEAR(recsys::cosine(e.row(1), e.row(1), 2), 1.0f);
    CHECK_NEAR(recsys::cosine(e.row(0), e.row(2), 2), 0.6f);

    Embeddings zeros(2, 4);
    CHECK_NEAR(recsys::cosine(zeros.row(0), e.row(0), 2), 0.0f);

    bool threw = false;
    try {
        Embeddings bad(2, 2, std::vector<float>(3));
    } catch (const std::invalid_argument&) {
        threw = true;
    }
    CHECK(threw);
    return 0;
}
