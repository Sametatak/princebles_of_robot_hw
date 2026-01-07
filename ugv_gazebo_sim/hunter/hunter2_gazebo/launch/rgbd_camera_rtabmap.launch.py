import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch.conditions import IfCondition, UnlessCondition
from launch_ros.actions import Node

def generate_launch_description():

    # 1. PARAMETRE VE KONFİGÜRASYONLAR
    use_sim_time = LaunchConfiguration('use_sim_time')
    localization = LaunchConfiguration('localization')
    
    # Görseldeki topik yapılarına göre prefix tanımları
    camera_prefix = '/hunter2/camera/d435'
    lidar_topic = '/hunter2/helios32_lidar_plugin/out'

    parameters = {
        'frame_id': 'base_link', # Hunter robotunun ana gövde frame'i
        'use_sim_time': use_sim_time,
        'subscribe_rgbd': True,
        'subscribe_scan': False, # Lidar'ı şimdilik kapalı tutuyoruz, sadece RGB-D
        'approx_sync': True,
        'use_action_for_goal': True,
        'Reg/Strategy': '0',      # 0=Visual Odometry (Görsel Odometri)
        'Grid/FromDepth': 'True', # Engel haritasını derinlik kamerasından çıkar
        'RGBD/AngularUpdate': '0.01',
        'RGBD/LinearUpdate': '0.01',
        'Mem/IncrementalMemory': 'True', # Yeni harita oluşturma açık
    }

    # 2. TOPİC REMAPPINGS (Görseldeki isimlerle eşleştirme)
    remappings = [
        ('rgb/image', f'{camera_prefix}/image_raw'),
        ('depth/image', f'{camera_prefix}/depth/image_raw'),
        ('rgb/camera_info', f'{camera_prefix}/camera_info'),
        ('rgbd_image', '/hunter2/rgbd_image'), # Senkronize edilmiş ara veri
        ('odom', '/hunter2/visual_odom')       # Üretilen görsel odometri
    ]

    return LaunchDescription([

        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument('localization', default_value='false'),

        # A. RGBD-Sync: Görüntü, Derinlik ve Kamera bilgisini tek pakette toplar
        Node(
            package='rtabmap_sync', executable='rgbd_sync', output='screen',
            parameters=[{'approx_sync': True, 'use_sim_time': use_sim_time}],
            remappings=remappings),

        # B. RGBD-Odometry: Kameradan gelen 'rgbd_image' üzerinden robotun konumunu hesaplar
        Node(
            package='rtabmap_odom', executable='rgbd_odometry', output='screen',
            parameters=[parameters],
            remappings=remappings),

        # C. RTAB-Map SLAM: Haritalama ve döngü kapatma (Loop Closure) yapar
        Node(
            condition=UnlessCondition(localization),
            package='rtabmap_slam', executable='rtabmap', output='screen',
            parameters=[parameters],
            remappings=remappings,
            arguments=['-d']), # Başlarken eski veritabanını temizler

        # D. Localization Modu (Sadece haritada gezinmek için)
        Node(
            condition=IfCondition(localization),
            package='rtabmap_slam', executable='rtabmap', output='screen',
            parameters=[parameters,
              {'Mem/IncrementalMemory': 'False',
               'Mem/InitWMWithAllNodes': 'True'}],
            remappings=remappings),

        # E. RTAB-Map Viz: Görselleştirme arayüzü
        Node(
            package='rtabmap_viz', executable='rtabmap_viz', output='screen',
            parameters=[parameters],
            remappings=remappings),
    ])
