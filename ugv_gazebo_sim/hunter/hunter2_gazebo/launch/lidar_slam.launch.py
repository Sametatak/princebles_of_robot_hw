import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition, UnlessCondition
from launch_ros.actions import Node

def generate_launch_description():

    use_sim_time = LaunchConfiguration('use_sim_time')
    localization = LaunchConfiguration('localization')
    
    lidar_topic = '/hunter2/helios32_lidar_plugin/out'
    imu_topic = '/imu' # Eklenen IMU topiği

    parameters = {
        'frame_id': 'base_link',
        'use_sim_time': use_sim_time,
        'subscribe_depth': False,
        'subscribe_rgb': False,
        'subscribe_scan_cloud': True,
        'approx_sync': True,
        'wait_for_transform': 0.2,
        
        # --- IMU AYARLARI ---
        'wait_for_imu_to_init': True,     # IMU verisi gelmeden sistemi başlatma
        'Optimizer/GravitySigma': '0.3',  # Yerçekimi optimizasyonu hassasiyeti (0 ise kapalı)
        
        # --- SLAM AYARLARI ---
        'Reg/Strategy': '1',              # 1=ICP
        'Reg/Force3DoF': 'False',
        'RGBD/ProximityBySpace': 'True',
        'RGBD/AngularUpdate': '0.1',
        'RGBD/LinearUpdate': '0.1',
        
        # --- ICP PARAMETRELERİ ---
        'Icp/VoxelSize': '0.2',
        'Icp/PointToPlane': 'True',
        'Icp/Iterations': '30',
        'Icp/EppurSiMuove': 'True',       # Hareket halindeyken ICP'yi iyileştirir
    }

    remappings = [
        ('scan_cloud', lidar_topic),
        ('imu', imu_topic),               # IMU girişi eklendi
        ('odom', '/hunter2/icp_odom')
    ]

    return LaunchDescription([

        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument('localization', default_value='false'),

        # 1. ICP Odometry: LiDAR + IMU kombinasyonu
        Node(
            package='rtabmap_odom', executable='icp_odometry', output='screen',
            parameters=[parameters],
            remappings=remappings),

        # 2. RTAB-Map SLAM
        Node(
            condition=UnlessCondition(localization),
            package='rtabmap_slam', executable='rtabmap', output='screen',
            parameters=[parameters],
            remappings=remappings,
            arguments=['-d']),

        # 3. Localization Modu
        Node(
            condition=IfCondition(localization),
            package='rtabmap_slam', executable='rtabmap', output='screen',
            parameters=[parameters,
              {'Mem/IncrementalMemory': 'False',
               'Mem/InitWMWithAllNodes': 'True'}],
            remappings=remappings),

        # 4. Viz
        Node(
            package='rtabmap_viz', executable='rtabmap_viz', output='screen',
            parameters=[parameters],
            remappings=remappings),
    ])
