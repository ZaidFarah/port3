import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    pkg_ntu_robotsim = get_package_share_directory('ntu_robotsim')
    pkg_nav2_bringup = get_package_share_directory('nav2_bringup')
    pkg_solution = get_package_share_directory('portfolio3_pkg')
    
    # --- TASK 3: Unified Launch ---
    # Starts all components with ONE command.

    # 0. Gazebo + Maze (Simulation environment)
    maze_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ntu_robotsim, 'launch', 'maze.launch.py')
        )
    )

    # 1. Robot Spawn + Bridge + State Publisher
    robot_sim = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_ntu_robotsim, 'launch', 'single_robot_sim.launch.py')
        )
    )

    # 2. TASK 2: TF Chain Complete
    # map → odom (Static bypass for piecewise exploration)
    static_map_to_odom = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_map_to_odom',
        arguments=['0', '0', '0', '0', '0', '0', '1', 'map', 'odom'],
        parameters=[{'use_sim_time': True}]
    )

    # odom → base_link (Using odom_to_tf tool)
    odom_to_tf = Node(
        package='odom_to_tf_ros2',
        executable='odom_to_tf',
        name='odom_to_tf_node',
        parameters=[
            {'odom_topic': '/odom_ground_truth'},
            {'use_sim_time': True},
            {'frame_id': 'odom'},
            {'child_frame_id': 'base_link'}
        ]
    )

    # base_link → realsense (Static transform from SDF pose)
    static_base_to_realsense = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='static_base_to_realsense',
        arguments=['0.1', '0', '0.19', '0', '0', '0', '1', 'base_link', 'realsense'],
        parameters=[{'use_sim_time': True}]
    )

    # 3. TASK 1: OctoMap (Filtered)
    # Using our optimized launch file
    octomap_filtered = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_solution, 'launch', 'octomap_filtered.launch.py')
        ),
        launch_arguments={
            'frame_id': 'map',
            'base_frame_id': 'base_link',
            'input_cloud_topic': '/rgbd_camera/points',
            'resolution': '0.05'
        }.items()
    )

    # 4. TASK 2: Nav2 Integration
    # Using our custom nav2_params.yaml
    nav2_params_path = os.path.join(pkg_solution, 'config', 'nav2_params.yaml')
    nav2_bringup = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_nav2_bringup, 'launch', 'navigation_launch.py')
        ),
        launch_arguments={
            'use_sim_time': 'True',
            'params_file': nav2_params_path,
            'autostart': 'True',
            'use_composition': 'False'
        }.items()
    )

    return LaunchDescription([
        maze_sim,
        robot_sim,
        static_map_to_odom,
        odom_to_tf,
        static_base_to_realsense,
        octomap_filtered,
        nav2_bringup
    ])
