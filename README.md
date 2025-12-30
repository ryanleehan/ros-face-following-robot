# AIoT Face Following Robot (ROS + MediaPipe)

這是一個基於 ROS 與 MediaPipe 的機器人專案。機器人能夠透過攝影機即時偵測人臉，並利用 Visual Servoing 自動調整角度與距離，保持人臉在畫面中央。

**Key Features:**
* Real-time Face Detection (MediaPipe Tasks API)
* Angular Control: Rotates to align face with image center.
* Distance Control: Moves forward/backward to maintain face size.
* Search Mode: Spins automatically when no face is detected.

## Hardware Requirements
* **Robot Platform**: TurtleBot3 Burger
* **Computer**: Raspberry Pi 4 / Laptop
* **Camera**: Raspberry Pi Camera

## Software Requirements
* **OS**: Ubuntu 20.04 (LTS)
* **Middleware**: ROS Noetic
* **Python Version**: Python 3.x
* **Python Libraries**:
  * `rospy`
  * `opencv-python`
  * `mediapipe`
  * `cv_bridge`


## Installation

1. **Clone the repository**
    ```
    cd ~/catkin_ws/src
    git clone https://github.com/ryanleehan/ros-face-following-robot
    cd ..
    catkin_make
    source devel/setup.bash
    ```

2. **Install Dependencies**
    ```
    pip3 install mediapipe opencv-python
    ```

3. **Check Model Path**
    * Download the blaze_face_short_range.tflite model.
    * Open mp_face_follow.py and update the model_asset_path to your actual path:
    ```
    model_asset_path='/home/[your_username]/catkin_ws/src/cv_tutorial/models/blaze_face_short_range.tflite'
    ```


## Usage

1. **Launch ROS Core**
    ```
    roscore
    ```

2. **Start the Robot Base**
    ```
    roslaunch turtlebot3_bringup turtlebot3_robot.launch
    ```

3. **Run the Face Follow Node**
    ```
    rosrun cv_tutorial mp_face_follow.py
    ```