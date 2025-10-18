#!/usr/bin/env python3

#COMPLETE SUBSCIRBER

import rclpy
from rclpy.node import Node
from RobotDogDriver.Go1MiniDriver import Driver
Robot = Driver()

#import the String message, from example_interfaces pakcage
from example_interfaces.msg import String


#create a class passing the Node class as argument
class MyNode(Node):

    #node initiation function
    def __init__(self):
        #consturcting the node, it will be come the "self" object of the class
        super().__init__("twistControl")
        

        #create a subsciber object
        self.subscription = self.create_subscription(String,'/dog_vel_cmd',self.listener_callback,10)

    #definde a callback function for the subsciber, this function, is called when a new message is recieved
    #this funciton has self (inside the class) and msg The Ros message as argument

    def listener_callback(self, msg):
        self.get_logger().info("The velocities (Xdot, Ydot, Thetadot) are:\n")
        self.get_logger().info(msg.data)
        coordinates=msg.data.split(",")
        Robot.Move(coordinates[0],coordinates[1],coordinates[2]) #Xdot, Ydot, Thetadot
        self.get_logger().info("The dog has successfully moved")


def main():
    #start Ros communication
    rclpy.init()

    #define a node, give it a name (node constructor)
    node = MyNode()

    #keeps the ros communication spinning (keep your program running)
    rclpy.spin(node)
    
    #destroy node (optional, to be cleared in the backround or it will be done by garbage collector
    node.destroy_node()

    #shutdown ros communication
    rclpy.shutdown()


if __name__ == "__main__":
    main()