import sys

import rclpy
from rclpy.node import Node

from strings_interfaces.srv import StringService
from example_interfaces.msg import String

class MyNode(Node):

    def __init__(self):
        super().__init__('middleNode')

        #create 3 subscriptions to the 3 cameras
        self.subscription_left = self.create_subscription(String,'/red_object/status_left',self.cam_left_callback,10)
        self.subscription_right = self.create_subscription(String,'/red_object/status_right',self.cam_right_callback,10)
        self.subscription_front = self.create_subscription(String,'/red_object/status_front',self.cam_front_callback,10)
        #create publisher to move robot to the object
        self.publisher_ = self.create_publisher(String, "/dog_vel_cmd", 10)
        #create client to communicate with the LLM
        self.cli = self.create_client(StringService, 'LLM')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('service not available, waiting again...')
        self.req = StringService.Request()
        #create server to handle the user (Client) request
        self.srv = self.create_service(StringService, 'user_request', self.user_request_callback)

    #for the server that communicates with the user (cient)
    def user_request_callback(self, request, response):
        self.request_data = request.request_data
        self.response = self.send_request()
        return self.response
    #for the 3 cameras subscriptions
    def cam_left_callback(self, msg):
        self.cam_left_value = msg.data
    def cam_right_callback(self, msg):
        self.cam_right_value = msg.data
    def cam_front_callback(self, msg):
        self.cam_front_value = msg.data
    #for the client to the LLM
    def send_request(self):
        prompt = "My dog robot has 3 cameras, one on the left, one on the right, one at the front. On each of these cameras, I have identified the absence or presence of a red object. In case of absence, the Camera value is 'None', in case of presence, the Camera value is 'x coordinate, y coordinate, position relative to camera frame'. The following are the Camera values: \n Camera Left Value: %s \nCamera Right Value: %s \nCamera Front Value: %s \nThe user can ask two types of questions:\n'Where is the object?': in this case you will respond as follows: left/right/front, position of the object relative to the corresponding camera frame.\n'Go to the object': in that case, you will answer with the velocities needed to attain the object as follows: 1,x',y',theta' (direct values, no labels). Fill x' and y' depending on the position of the object relative to the frame (ignore the coordinates given, just work with the position relative to the frame): x' = 0.25 to move forward or -0.25 for backward. y': 0.25 to move left or -0.25 for right. Now identify in which camera the object is, and fill theta' the angular velocity to turn to this camera: 0.25 to rotate left or -0.25 to rotate right. You can assign the value 0 if there is no rotation or movement needed. Use values of 0.25 or -0.25 where needed. Ignore whether the position is upper, lower, or middle. After rotation, adjust y' based on the relative position (left, right, or none)..\nFor both types of questions, in the case where there is no object, respond with 'No object found'.\nThe user input is as follows: %s \nBe concise, i.e only reply as mentioned" %(self.cam_left_value,self.cam_right_value,self.cam_front_value,self.request_data)
        self.req.request_data = prompt
        self.future = self.cli.call_async(self.req)
        rclpy.spin_until_future_complete(self, self.future)
        if self.future.result().response_data[0] == '1':
            self.get_logger().info("Going to the object")
            self.pub(self.future.result().response_data[2:])
        return self.future.result()
    #for the publisher that will move the robot
    def pub(self,coordinates):
        #create a message
        msg = String()
        #fill the "data" field of this message
        msg.data = coordinates

        #pulish the message with the publisher
        self.publisher_.publish(msg)


def main(args=None):
    rclpy.init(args=args)

    middleNode = MyNode()

    rclpy.spin(middleNode)

    middleNode.destroy_node()
    
    rclpy.shutdown()


if __name__ == '__main__':
    main()
