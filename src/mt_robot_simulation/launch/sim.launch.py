import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    # 获取包路径
    pkg_share = FindPackageShare(package='mt_robot_simulation').find('mt_robot_simulation')
    xacro_file = os.path.join(pkg_share, 'urdf', 'my_robot_urdf.xacro')
    rviz_config = os.path.join(pkg_share, 'rviz', 'sim.rviz')
    
    print(f"XACRO file: {xacro_file}")
    print(f"RViz config: {rviz_config}")
    print(f"RViz config exists: {os.path.exists(rviz_config)}")

    # 使用 Command 解析 xacro
    robot_description = Command(['xacro ', xacro_file])

    # 启动 robot_state_publisher 节点
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description
        }]
    )

    # 启动 Gazebo
    gazebo_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([os.path.join(
            get_package_share_directory('gazebo_ros'), 'launch', 'gazebo.launch.py'
        )]),
        launch_arguments={
            'world': os.path.join(pkg_share, 'worlds', 'my_worlds.world'),
            'verbose': 'true',
        }.items()
    )

    # 生成实体
    spawn_entity_node = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description', '-entity', 'mt_robot', '-x', '0', '-y', '0', '-z', '0.3'],
        output='screen'
    )

    # 启动 RViz2
    rviz2_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config],
        output='screen'
    )

    # 启动键盘控制节点（关键添加！）
    keyboard_node = Node(
        package='mt_robot_simulation',
        executable='teleop_keyboard.py',
        name='teleop_keyboard',
        output='screen',
        prefix='xterm -e',  # 在新终端窗口中运行，这样键盘输入才能正常工作
    )

    # 延迟生成实体
    delayed_spawn = TimerAction(
        period=5.0,
        actions=[spawn_entity_node]
    )

    return LaunchDescription([
        gazebo_launch,
        robot_state_publisher_node,
        rviz2_node,
        keyboard_node,  # 添加键盘控制节点
        delayed_spawn,
    ])