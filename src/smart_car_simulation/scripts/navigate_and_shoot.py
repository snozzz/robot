#!/usr/bin/env python
import rospy
import actionlib
from move_base_msgs.msg import MoveBaseAction, MoveBaseGoal
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

class NavigateAndShoot:
    def __init__(self):
        rospy.init_node('navigate_and_shoot', anonymous=False)
        self.bridge = CvBridge()
        self.image_count = 0

        # 订阅摄像头话题
        rospy.Subscriber("/my_car/camera1/image_raw", Image, self.image_callback)
        self.latest_image = None

        # move_base action客户端
        self.move_base_client = actionlib.SimpleActionClient('move_base', MoveBaseAction)
        self.move_base_client.wait_for_server()
        rospy.loginfo("Connected to move_base server")

        # 定义路径点 [ (x, y, w), ... ]
        # 这些坐标需要你在RViz中精确获取
        self.waypoints = [
            # 从起点到人员区域1
            (2.0, 2.0, 1.0),   
            (-2.5, 2.0, 1.0), # 人员区域1拍照点
            # ... 更多路径点
            (-2.5, -2.5, 1.0), # 人员区域2拍照点
            # ... 更多路径点
            (4.0, -3.5, 1.0),  # 车牌区域拍照点
            (4.0, 4.0, 1.0)    # 终点
        ]
        self.capture_indices = {1, 3, 5} # 假设第1, 3, 5个点是拍照点

    def image_callback(self, msg):
        self.latest_image = msg

    def go_to_goal(self, x, y, w):
        goal = MoveBaseGoal()
        goal.target_pose.header.frame_id = "map"
        goal.target_pose.header.stamp = rospy.Time.now()
        goal.target_pose.pose.position.x = x
        goal.target_pose.pose.position.y = y
        goal.target_pose.pose.orientation.w = w

        rospy.loginfo(f"Sending goal: ({x}, {y})")
        self.move_base_client.send_goal(goal)
        wait = self.move_base_client.wait_for_result()
        if not wait:
            rospy.logerr("Action server not available!")
        else:
            return self.move_base_client.get_result()

    def run(self):
        for i, (x, y, w) in enumerate(self.waypoints):
            result = self.go_to_goal(x, y, w)
            if result:
                rospy.loginfo("Goal execution done!")
                if i in self.capture_indices:
                    rospy.loginfo("Reached a capture point. Taking a picture...")
                    rospy.sleep(1) # 等待图像稳定
                    if self.latest_image is not None:
                        try:
                            cv_image = self.bridge.imgmsg_to_cv2(self.latest_image, "bgr8")
                            file_name = f"capture_{self.image_count}.png"
                            cv2.imwrite(file_name, cv_image)
                            rospy.loginfo(f"Saved image as {file_name}")
                            self.image_count += 1
                        except Exception as e:
                            rospy.logerr(e)
        rospy.loginfo("All waypoints reached.")

if __name__ == '__main__':
    try:
        navigator = NavigateAndShoot()
        navigator.run()
    except rospy.ROSInterruptException:
        rospy.loginfo("Navigation test finished.")