from setuptools import find_packages, setup
import os 
from glob import glob

package_name = 'm_communication'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=["test"]),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='burak',
    maintainer_email='burak@todo.todo',
    description='Homework communication package',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'fake_robot = m_communication.fake_robot:main',
            'monitor = m_communication.monitor:main',
            'countdown_server = m_communication.countdown_server:main',
            'countdown_client = m_communication.countdown_client:main',
        ],
    },
)
