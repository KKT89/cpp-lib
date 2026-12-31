#pragma once
#include <vector>

#include "permutation/permutation_group.hpp"

inline std::vector<std::vector<int>> cube_rotations() {
    // 面の順は +x, -x, +y, -y, +z, -z。x 軸と z 軸の周りの 90 度回転で生成する。
    return permutation_group(6, {{0, 1, 4, 5, 3, 2}, {2, 3, 1, 0, 4, 5}});
}
