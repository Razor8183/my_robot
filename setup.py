from setuptools import setup
import os
from glob import glob

package_name = 'my_robot'

setup(
    name=package_name,
    version='0.0.0',
    packages=[],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),

        # Instalar todos los xacro/urdf
        (os.path.join('share', package_name, 'urdf'),
            glob('urdf/*')),

        # Instalar todos los launch files
        (os.path.join('share', package_name, 'launch'),
            glob('launch/*.launch.py')),

        # Instalar config (controllers.yaml)
        (os.path.join('share', package_name, 'config'),
            glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='razor',
    maintainer_email='razor@example.com',
    description='Robot description (URDF/Xacro)',
    license='MIT',
)
