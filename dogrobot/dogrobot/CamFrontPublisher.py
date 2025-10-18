import rclpy
from rclpy.node import Node
from std_msgs.msg import String  # Publishing "None" or "Value (x, y, position_label)"
import cv2
import numpy as np
import paramiko
import re
import threading
import time

# Remote Unitree robot details
hostname = "192.168.123.13"
port = 22
username = "unitree"
password = "123"
REMOTE_PATH = "/tmp/front.jpg"

# FFmpeg command to capture the camera stream
fuser_cmd = "fuser /dev/video1"
ffmpeg_cmd = (
    'ffmpeg -y -f v4l2 -video_size 1856x800 -i /dev/video1 '
    '-vf "fps=10,crop=928:800:0:0,scale=464:400" -update 1 /tmp/front.jpg'
)

class RedObjectDetector(Node):
    def __init__(self):
        super().__init__('red_object_detector_front')

        # ROS2 Publisher
        self.publisher = self.create_publisher(String, '/red_object/status_front', 10)

        # Start the camera stream
        self.start_camera_feed()

        # Start image processing and publishing in a separate thread
        self.thread = threading.Thread(target=self.fetch_and_process)
        self.thread.start()

    def start_camera_feed(self):
        """Starts the camera feed on the Unitree robot using SSH."""
        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        client.connect(hostname, port, username, password)

        try:
            # Check if another process is using /dev/video1
            stdin, stdout, stderr = client.exec_command(fuser_cmd)
            output = stdout.read().decode().strip()

            # Kill any existing process using the camera
            pid_match = re.search(r"(\d+)", output)
            if pid_match:
                pid = pid_match.group(1)
                self.get_logger().info(f"Killing process: {pid}")
                kill_cmd = f"sudo -S kill -9 {pid}"
                stdin, stdout, stderr = client.exec_command(kill_cmd, get_pty=True)
                stdin.write(password + "\n")
                stdin.flush()
                self.get_logger().info(stdout.read().decode())

            # Start ffmpeg for video streaming
            self.get_logger().info("Starting ffmpeg...")
            stdin, stdout, stderr = client.exec_command(ffmpeg_cmd)
            time.sleep(2)  # Allow ffmpeg some time to start

        finally:
            client.close()

    def fetch_and_process(self):
        """Continuously fetches images, detects red objects, and publishes results."""
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, username=username, password=password)
        sftp = ssh.open_sftp()

        while True:
            try:
                # Fetch the latest frame from the remote server
                sftp.get(REMOTE_PATH, "front.jpg")
                img = cv2.imread("front.jpg")

                if img is not None:
                    detected, x, y, w, h, center_x, center_y, position_label = self.detect_red_object(img)

                    # Prepare the message
                    msg = String()
                    if detected:
                             # Show the livestream (no text overlay)
                        
                        # Draw bounding box & center circle (optional visual)
                        cv2.rectangle(img, (x, y), (x + w, y + h), (0, 255, 0), 2)
                        cv2.circle(img, (center_x, center_y), 5, (0, 255, 0), -1)

                        # Publish only the data you want
                        msg.data = f"Value ({center_x}, {center_y}, {position_label})"
                    else:
                        msg.data = "None"
                    
                    self.show_stream(img)

                    self.publisher.publish(msg)
                    self.get_logger().info(f'Published: {msg.data}')

                    

               

            except Exception as e:
                self.get_logger().error(f"Error: {e}")

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        sftp.close()
        ssh.close()
        cv2.destroyAllWindows()

    def detect_red_object(self, image):
        """
        Detects the largest red object in the frame.
        Returns (detected, x, y, w, h, center_x, center_y, position_label).
        """
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

        # Define red color range
        lower_red1 = np.array([0, 120, 70])
        upper_red1 = np.array([10, 255, 255])
        lower_red2 = np.array([170, 120, 70])
        upper_red2 = np.array([180, 255, 255])

        # Create red mask
        mask1 = cv2.inRange(hsv, lower_red1, upper_red1)
        mask2 = cv2.inRange(hsv, lower_red2, upper_red2)
        mask = mask1 + mask2

        # Find contours
        contours, _ = cv2.findContours(mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        if contours:
            largest_contour = max(contours, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(largest_contour)
            center_x = x + w // 2
            center_y = y + h // 2

            # Figure out which region (upper left, center, etc.) the object is in
            position_label = self.get_position_label(center_x, center_y, image.shape[1], image.shape[0])
            return True, x, y, w, h, center_x, center_y, position_label

        return False, None, None, None, None, None, None, None

    def get_position_label(self, center_x, center_y, width, height):
        """
        Returns a simple label indicating where the center point lies
        in a 3x3 grid: e.g., 'upper left', 'middle center', 'bottom right'.
        """
        w_third = width / 3
        h_third = height / 3

        # Vertical position
        if center_y < h_third:
            vertical_pos = "upper"
        elif center_y < 2 * h_third:
            vertical_pos = "middle"
        else:
            vertical_pos = "bottom"

        # Horizontal position
        if center_x < w_third:
            horizontal_pos = "left"
        elif center_x < 2 * w_third:
            horizontal_pos = "center"
        else:
            horizontal_pos = "right"

        return f"{vertical_pos} {horizontal_pos}"

    def show_stream(self, img):
        """Displays the live camera stream (with bounding box/circle only)."""
        cv2.imshow("Live Stream", img)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = RedObjectDetector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()