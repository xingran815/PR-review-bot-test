cmake_minimum_required(VERSION 3.20)
project(recsys LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(MPI REQUIRED COMPONENTS CXX)

add_library(recsys
  src/embeddings.cpp
  src/collective.cpp
  src/similar.cpp
)
target_include_directories(recsys PUBLIC include)
target_link_libraries(recsys PUBLIC MPI::MPI_CXX)
target_compile_options(recsys PRIVATE -Wall -Wextra -Werror)

enable_testing()

# Runs an MPI test program on NP ranks.
function(add_mpi_test name np)
  add_executable(${name} tests/${name}.cpp)
  target_link_libraries(${name} PRIVATE recsys)
  target_compile_options(${name} PRIVATE -Wall -Wextra -Werror)
  add_test(NAME ${name}
    COMMAND ${MPIEXEC_EXECUTABLE} ${MPIEXEC_NUMPROC_FLAG} ${np} --oversubscribe
            ${MPIEXEC_PREFLAGS} $<TARGET_FILE:${name}> ${MPIEXEC_POSTFLAGS})
endfunction()

add_executable(test_embeddings tests/test_embeddings.cpp)
target_link_libraries(test_embeddings PRIVATE recsys)
target_compile_options(test_embeddings PRIVATE -Wall -Wextra -Werror)
add_test(NAME test_embeddings COMMAND test_embeddings)

add_executable(test_similar tests/test_similar.cpp)
target_link_libraries(test_similar PRIVATE recsys)
target_compile_options(test_similar PRIVATE -Wall -Wextra -Werror)
add_test(NAME test_similar COMMAND test_similar)

add_mpi_test(test_collective 3)
