import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg_share = get_package_share_directory("m_communication")
    config_path = os.path.join(pkg_share, "config", "robot.yaml")

    robot_name_arg = DeclareLaunchArgument(
        "robot_name",
        default_value="r1",
        description="Birinci robotun adi",
    )

    fake_robot_1 = Node(
        package="m_communication",
        executable="fake_robot",
        name="fake_robot",
        namespace="robot1",
        parameters=[config_path, {"robot_name": LaunchConfiguration("robot_name")}],
        output="screen",
    )

    monitor_1 = Node(
        package="m_communication",
        executable="monitor",
        name="monitor",
        namespace="robot1",
        parameters=[config_path],
        output="screen",
    )

    fake_robot_2 = Node(
        package="m_communication",
        executable="fake_robot",
        name="fake_robot",
        namespace="robot2",
        parameters=[config_path, {"robot_name": "r2"}],
        output="screen",
    )

    monitor_2 = Node(
        package="m_communication",
        executable="monitor",
        name="monitor",
        namespace="robot2",
        parameters=[config_path],
        output="screen",
    )

    return LaunchDescription([
        robot_name_arg,
        fake_robot_1,
        monitor_1,
        fake_robot_2,
        monitor_2,
    ])