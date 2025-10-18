#sample code for clinet

import sys

from strings_interfaces.srv import StringService
import rclpy
from rclpy.node import Node


class MinimalClientAsync(Node):

    def __init__(self):
        super().__init__('userNode')
        self.cli = self.create_client(StringService, 'user_request')
        while not self.cli.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('service not available, waiting again...')
        self.req = StringService.Request()

    def send_request(self, request_data):
        self.req.request_data = request_data
        self.future = self.cli.call_async(self.req)
        rclpy.spin_until_future_complete(self, self.future)
        return self.future.result()


def main(args=None):
    rclpy.init(args=args)

    user_client = MinimalClientAsync()
    response = user_client.send_request(" ".join(sys.argv[1:]))
    if response.response_data[0] == '1': #if the user asked to go to the object which is present
        user_client.get_logger().info(
        'Your request: \n%s \nhas been executed' % (" ".join(sys.argv[1:])))
    else:
        user_client.get_logger().info(
        'The answer to your request: %s is: \n%s' % (" ".join(sys.argv[1:]), response.response_data))
    
    user_client.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()