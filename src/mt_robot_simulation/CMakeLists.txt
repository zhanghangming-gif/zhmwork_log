cmake_minimum_required(VERSION 3.8)
project(mt_robot_simulation)

# 默认使用 C++ 14
if(NOT CMAKE_CXX_STANDARD)
  set(CMAKE_CXX_STANDARD 14)
endif()

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

# 查找依赖
find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(gazebo_ros REQUIRED)
find_package(gazebo_plugins REQUIRED)
find_package(robot_state_publisher REQUIRED)
find_package(xacro REQUIRED)


# 安装启动文件
install(DIRECTORY launch
  DESTINATION share/${PROJECT_NAME}
)

# 安装 URDF 模型文件
install(DIRECTORY urdf
  DESTINATION share/${PROJECT_NAME}
)

# 安装 Gazebo 世界文件
install(DIRECTORY worlds
  DESTINATION share/${PROJECT_NAME}
)

# 安装 RViz 配置文件
install(DIRECTORY rviz
  DESTINATION share/${PROJECT_NAME}
)

# 安装 Gazebo 模型文件（如果存在）
if(EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/models)
  install(DIRECTORY models
    DESTINATION share/${PROJECT_NAME}
  )
endif()

# 安装配置文件
if(EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/config)
  install(DIRECTORY config
    DESTINATION share/${PROJECT_NAME}
  )
endif()

# 安装 Python 可执行脚本（最小自动驾驶示例）
if(EXISTS ${CMAKE_CURRENT_SOURCE_DIR}/scripts)
  install(PROGRAMS
    scripts/auto_avoid.py
    scripts/teleop_keyboard.py
    DESTINATION lib/${PROJECT_NAME}
  )
endif()

ament_package()