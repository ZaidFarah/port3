import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch_ros.actions import Node
from launch.substitutions import LaunchConfiguration
from launch.actions import DeclareLaunchArgument

def generate_launch_description():
    return LaunchDescription([
        # --- TASK 1: Ground Filtering Configuration ---
        DeclareLaunchArgument('input_cloud_topic', default_value='/rgbd_camera/points'),
        DeclareLaunchArgument('resolution', default_value='0.05'), # Higher detail
        DeclareLaunchArgument('frame_id', default_value='map'), # Map frame is parent
        DeclareLaunchArgument('base_frame_id', default_value='base_link'), # Robot base for filtering
        
        # Ground filtering parameters (Requirement 1)
        DeclareLaunchArgument('filter_ground', default_value='true'),
        DeclareLaunchArgument('ground_filter_distance', default_value='0.04'),
        DeclareLaunchArgument('ground_filter_angle', default_value='0.15'),
        DeclareLaunchArgument('ground_filter_plane_distance', default_value='0.07'),

        Node(
            package='octomap_server2',
            executable='octomap_server',
            name='octomap_server',
            output='screen',
            # Task 1: Remap RGB-D point cloud to cloud_in
            remappings=[('cloud_in', LaunchConfiguration('input_cloud_topic'))],
            parameters=[{
                'resolution': LaunchConfiguration('resolution'),
                'frame_id': LaunchConfiguration('frame_id'),
                'base_frame_id': LaunchConfiguration('base_frame_id'),
                'filter_ground': LaunchConfiguration('filter_ground'),
                'ground_filter/distance': LaunchConfiguration('ground_filter_distance'),
                'ground_filter/angle': LaunchConfiguration('ground_filter_angle'),
                'ground_filter/plane_distance': LaunchConfiguration('ground_filter_plane_distance'),
                'use_sim_time': True,
                'compress_map': True,
                'latch': True
            }]
        )
    ])
