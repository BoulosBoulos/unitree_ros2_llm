from setuptools import setup

package_name = 'dogrobot'

setup(
    name=package_name,
    version='0.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='joelleachkar',
    maintainer_email='joelleachkar@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            "twistcontrol=dogrobot.twistcontrol:main",
            "userNode=dogrobot.userNode:main",
            "middlenode=dogrobot.middlenode:main",
            "CamFrontPublisher=dogrobot.CamFrontPublisher:main",
            "CamLeftPublisher=dogrobot.CamLeftPublisher:main",
            "CamRightPublisher=dogrobot.CamRightPublisher:main"
        ],
    },
)
