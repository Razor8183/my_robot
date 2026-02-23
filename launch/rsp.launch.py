import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import LaunchConfiguration, Command
from launch.actions import DeclareLaunchArgument
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():

    # =========================
    # Launch arguments
    # =========================

    use_sim_time = LaunchConfiguration('use_sim_time')
    sim_mode = LaunchConfiguration('sim_mode')

    # =========================
    # Xacro → URDF
    # =========================

    pkg_path = get_package_share_directory('my_robot')
    xacro_file = os.path.join(pkg_path, 'urdf', 'mecanum_bot.urdf.xacro')

    controllers_yaml = os.path.join(
        pkg_path,
        'config',
        'controllers.yaml'
    )

    robot_description = {
        'robot_description': ParameterValue(
            Command([
                'xacro ',
                xacro_file,
                ' sim_mode:=', sim_mode,
                ' controllers_file:=', controllers_yaml
            ]),
            value_type=str
        )
    }

    # =========================
    # Robot State Publisher
    # =========================

    node_robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[
            robot_description,
            {'use_sim_time': use_sim_time}
        ]
    )

    return LaunchDescription([

        DeclareLaunchArgument(
            'use_sim_time',
            default_value='true',
            description='Use simulation clock'
        ),

        DeclareLaunchArgument(
            'sim_mode',
            default_value='true',
            description='Use Gazebo simulation hardware'
        ),

        node_robot_state_publisher
    ])
