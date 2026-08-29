cmake_minimum_required(VERSION 3.16)
project(packctl LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)

add_executable(packctl
    orch/packctl.cpp
    orch/phase_rdx.cpp
    orch/phase_txp.cpp
    orch/phase_pvn.cpp
    rdx/edge_fold.cpp
    rdx/edge_note.cpp
    txp/rank_walk.cpp
    txp/rank_note.cpp
    pvn/bond_mix.cpp
    pvn/bond_note.cpp
)

target_include_directories(packctl PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}/orch"
)

target_compile_options(packctl PRIVATE -Wall -Wextra)
