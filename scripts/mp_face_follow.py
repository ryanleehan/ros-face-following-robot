#!/usr/bin/env python3

import rospy
import cv2
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision
from sensor_msgs.msg import CompressedImage
from geometry_msgs.msg import Twist
from cv_bridge import CvBridge


bridge = CvBridge()
pub = None  # /cmd_vel publisher

base_options = python.BaseOptions(
    model_asset_path='/home/user/catkin_ws/src/cv_tutorial/models/blaze_face_short_range.tflite'
)
options = vision.FaceDetectorOptions(base_options=base_options)
detector = vision.FaceDetector.create_from_options(options)

KP_ANG = 0.004
KP_DIST = 0.001


def image_cb(msg):
    global bridge, detector, pub

    frame = bridge.compressed_imgmsg_to_cv2(msg, 'bgr8')
    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

    mp_img = mp.Image(
        image_format=mp.ImageFormat.SRGB,
        data=frame_rgb
    )
    detection_result = detector.detect(mp_img)

    img = mp_img.numpy_view()
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    twist = Twist()
    face_used_for_control = False

    if detection_result:
        height, width, _ = img.shape

        for detection in detection_result.detections:
            bbox = detection.bounding_box
            x1 = bbox.origin_x
            y1 = bbox.origin_y
            x2 = bbox.origin_x + bbox.width
            y2 = bbox.origin_y + bbox.height

            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 255), 2)

            for keypoint in detection.keypoints:
                cx_kp = int(keypoint.x * width)
                cy_kp = int(keypoint.y * height)
                cv2.circle(img, (cx_kp, cy_kp), 2, (255, 0, 255), 2)

            category = detection.categories[0]
            probability = round(category.score, 2)
            score = str(probability * 100) + "%"
            cv2.putText(img, score, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 1,
                        (0, 255, 0), 2)

            if not face_used_for_control:
                face_used_for_control = True

                face_cx = (x1 + x2) / 2.0
                center_x = width / 2.0
                error_x = face_cx - center_x

                ang = -KP_ANG * float(error_x)

                face_h = (y2 - y1)
                target_h = height * 0.35
                error_h = target_h - face_h

                lin = KP_DIST * float(error_h)

                if ang > 1.0:
                    ang = 1.0
                if ang < -1.0:
                    ang = -1.0

                if lin > 0.15:
                    lin = 0.15
                if lin < -0.10:
                    lin = -0.10

                twist.linear.x = lin
                twist.angular.z = ang

                cv2.line(img,
                         (int(center_x), 0),
                         (int(center_x), height),
                         (255, 0, 0), 2)
                cv2.circle(img,
                           (int(face_cx), int((y1 + y2) / 2.0)),
                           4, (0, 0, 255), -1)
    else:
        twist.linear.x = 0.0
        twist.angular.z = 0.3

    if pub is not None:
        pub.publish(twist)

    cv2.imshow("MediaPipe Face Detection", img)
    cv2.waitKey(1)


def main():
    global pub
    rospy.init_node("mp_face_detec2_ros")

    pub = rospy.Publisher("/cmd_vel", Twist, queue_size=1)

    rospy.Subscriber("/camera/image/compressed",
                     CompressedImage, image_cb, queue_size=1)

    rospy.spin()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
