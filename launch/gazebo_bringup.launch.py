import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch.actions import TimerAction, ExecuteProcess


def generate_launch_description():

    package_name = 'my_robot'

    # =============================
    # Robot State Publisher
    # =============================

    rsp = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory(package_name),
                'launch',
                'rsp.launch.py'
            )
        ),
        launch_arguments={
            'use_sim_time': 'true',
            'sim_mode': 'true'
        }.items()
    )

    # =============================
    # Joystick
    # =============================

    joystick = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory(package_name),
                'launch',
                'joystick.launch.py'
            )
        ),
        launch_arguments={'use_sim_time': 'true'}.items()
    )

    # =============================
    # Twist Mux
    # =============================

    twist_mux_params = os.path.join(
        get_package_share_directory(package_name),
        'config',
        'twist_mux.yaml'
    )

    twist_mux = Node(
        package="twist_mux",
        executable="twist_mux",
        name="twist_mux", # <--- Agrega esta línea
        parameters=[twist_mux_params],
        output='screen'
    )


    # =============================
    # World
    # =============================

    world = LaunchConfiguration('world')

    world_arg = DeclareLaunchArgument(
        'world',
        default_value='empty.sdf',
        description='World file'
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('ros_gz_sim'),
                'launch',
                'gz_sim.launch.py'
            )
        ),
        launch_arguments={
            'gz_args': ['-r -v4 ', world],
            'on_exit_shutdown': 'true'
        }.items()
    )

    # =============================
    # ros2_control node
    # =============================

    controllers_yaml = os.path.join(
        get_package_share_directory(package_name),
        'config',
        'controllers.yaml'
    )

    # =============================
    # Spawn robot
    # =============================

    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-topic', 'robot_description',
            '-entity', 'mecanum_bot',
            '-x', '0',
            '-y', '0',
            '-z', '0',
        ],
        output='screen'
    )

    # =============================
    # Controllers
    # =============================

    start_joint_state_broadcaster = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "joint_state_broadcaster",
            "--controller-manager",
            "/controller_manager"
        ],
        output="screen",
    )
    

    start_mecanum_controller = Node(
        package="controller_manager",
        executable="spawner",
        arguments=[
            "mecanum_controller",
            "--controller-manager",
            "/controller_manager"
        ],
        output="screen",
    )

    # Delay para dar tiempo a que controller_manager arranque
    delayed_joint_state_spawner = TimerAction(
        period=8.0,
        actions=[start_joint_state_broadcaster]
    )

    delayed_mecanum_spawner = TimerAction(
        period=10.0,
        actions=[start_mecanum_controller]
    )


    # =============================
    # Bridge
    # =============================

    bridge_params = os.path.join(
        get_package_share_directory(package_name),
        'config',
        'gz_bridge.yaml'
    )

    ros_gz_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        parameters=[{'config_file': bridge_params}],
        output='screen'
    )

    return LaunchDescription([
        world_arg,
        gazebo,
        rsp,
        spawn_entity,
        delayed_joint_state_spawner,
        delayed_mecanum_spawner,
        joystick,
        twist_mux,
        ros_gz_bridge
    ])
