import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.substitutions import Command
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    pkg_jazzy_bot = get_package_share_directory('jazzy_bot')
    pkg_ros_gz_sim = get_package_share_directory('ros_gz_sim')

    # 1. Process Xacro file
    xacro_file = os.path.join(pkg_jazzy_bot, 'urdf', 'jazzy_bot.urdf.xacro')
    robot_desc = ParameterValue(Command(['xacro ','"', xacro_file,'"']), value_type=str)

    # 2. Start Robot State Publisher
    rsp = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_desc}]
    )

    # 3. Start Gazebo Sim (unpaused)
    gz_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ros_gz_sim, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': '-r empty.sdf'}.items(),
    )

    # 4. Spawn Robot Entity in Gazebo
    spawn_robot = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'jazzy_bot',
            '-topic', 'robot_description',
            '-z', '0.5' # Drop it from 0.5 meters high
        ],
        output='screen'
    )

    # 5. Bridge ROS 2 cmd_vel <-> Gazebo cmd_vel
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=['/cmd_vel@geometry_msgs/msg/Twist@gz.msgs.Twist'],
        output='screen'
    )

    return LaunchDescription([rsp, gz_sim, spawn_robot, bridge])
