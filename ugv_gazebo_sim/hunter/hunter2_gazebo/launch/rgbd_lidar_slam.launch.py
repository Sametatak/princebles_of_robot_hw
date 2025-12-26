import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition, UnlessCondition
from launch_ros.actions import Node

def generate_launch_description():

    # 1. PARAMETRELER
    use_sim_time = LaunchConfiguration('use_sim_time')
    localization = LaunchConfiguration('localization')
    
    # Sensör Topikleri
    camera_prefix = '/hunter2/camera/d435'
    lidar_topic = '/hunter2/helios32_lidar_plugin/out'
    imu_topic = '/imu'

    parameters = {
        'frame_id': 'base_link',
        'use_sim_time': use_sim_time,
        'subscribe_rgbd': True,           # Kamera verisi senkronize paket olarak gelecek
        'subscribe_scan_cloud': True,     # 3D LiDAR açık
        'approx_sync': True,
        'wait_for_transform': 0.2,
        
        # --- FÜZYON VE SLAM STRATEJİSİ ---
        'Reg/Strategy': '2',              # 0=Visual, 1=ICP, 2=Visual+ICP (Hibrit Mod)
        'Reg/Force3DoF': 'False',
        'RGBD/NeighborLinkRefining': 'True', # Komşu düğümleri ICP ile iyileştir
        'RGBD/ProximityBySpace': 'True',
        'RGBD/AngularUpdate': '0.1',
        'RGBD/LinearUpdate': '0.1',
        
        # --- IMU AYARLARI ---
        'wait_for_imu_to_init': True,
        'Optimizer/GravitySigma': '0.3',
        
        # --- ICP VE HARİTA AYARLARI ---
        'Icp/VoxelSize': '0.2',
        'Icp/PointToPlane': 'True',
        'Grid/FromDepth': 'False',        # Harita derinlik kamerasından değil, daha hassas olan LiDAR'dan oluşsun
        'Grid/RayTracing': 'True',        # LiDAR ile boş alanları (free space) hesapla
        'Grid/CellSize': '0.1',
    }

    # Topik Eşleştirmeleri
    remappings = [
        ('rgb/image', f'{camera_prefix}/image_raw'),
        ('depth/image', f'{camera_prefix}/depth/image_raw'),
        ('rgb/camera_info', f'{camera_prefix}/camera_info'),
        ('rgbd_image', '/hunter2/rgbd_image'), # Senkronize veri
        ('scan_cloud', lidar_topic),
        ('imu', imu_topic),
        ('odom', '/hunter2/icp_odom')          # Üretilen odometri
    ]

    return LaunchDescription([

        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument('localization', default_value='false'),

        # A. RGBD-Sync: Kameradan gelen görüntü ve derinliği tek pakete toplar
        Node(
            package='rtabmap_sync', executable='rgbd_sync', output='screen',
            parameters=[{'approx_sync': True, 'use_sim_time': use_sim_time}],
            remappings=remappings),

        # B. ICP-Odometry: LiDAR + IMU (Kamerayı odometri için değil, genellikle loop closure için kullanıyoruz)
        Node(
            package='rtabmap_odom', executable='icp_odometry', output='screen',
            parameters=[parameters],
            remappings=remappings),

        # C. RTAB-Map SLAM: Hibrit (Görsel + Geometrik) SLAM
        Node(
            condition=UnlessCondition(localization),
            package='rtabmap_slam', executable='rtabmap', output='screen',
            parameters=[parameters],
            remappings=remappings,
            arguments=['-d']),

        # D. Localization Modu
        Node(
            condition=IfCondition(localization),
            package='rtabmap_slam', executable='rtabmap', output='screen',
            parameters=[parameters,
              {'Mem/IncrementalMemory': 'False',
               'Mem/InitWMWithAllNodes': 'True'}],
            remappings=remappings),

        # E. RTAB-Map Viz
        Node(
            package='rtabmap_viz', executable='rtabmap_viz', output='screen',
            parameters=[parameters],
            remappings=remappings),
    ])
