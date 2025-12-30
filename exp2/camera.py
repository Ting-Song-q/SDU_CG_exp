import glm
import math

class Camera:
    def __init__(self, distance=40.0, angle_x=30.0, angle_y=45.0):
        self.distance = distance
        self.angle_x = angle_x
        self.angle_y = angle_y 
        self.target = glm.vec3(0.0, 0.0, 0.0)
        self.last_mouse_x = 0
        self.last_mouse_y = 0
        self.mouse_pressed = False
        self.rotate_speed = 0.3
        self.zoom_speed = 2.0
    
    def get_view_matrix(self):
        rad_x = math.radians(self.angle_x)
        rad_y = math.radians(self.angle_y)
    
        x = self.distance * math.cos(rad_x) * math.cos(rad_y)
        y = self.distance * math.cos(rad_x) * math.sin(rad_y)
        z = self.distance * math.sin(rad_x)
        
        position = glm.vec3(x, y, z)

        return glm.lookAt(position, self.target, glm.vec3(0.0, 0.0, 1.0))
    
    def process_mouse_movement(self, xpos, ypos):
        """处理鼠标移动"""
        if self.mouse_pressed:
            dx = xpos - self.last_mouse_x
            dy = ypos - self.last_mouse_y
            
            self.angle_y += dx * self.rotate_speed
            self.angle_x -= dy * self.rotate_speed
            
            # 限制俯仰角
            self.angle_x = max(-89.0, min(89.0, self.angle_x))
        
        self.last_mouse_x = xpos
        self.last_mouse_y = ypos
    
    def process_mouse_button(self, button, action):
        if button == 0:  # 左键
            self.mouse_pressed = (action == 1)
    
    def process_scroll(self, yoffset):
        # 滚轮
        self.distance -= yoffset * self.zoom_speed
        self.distance = max(10.0, min(100.0, self.distance))
    
    def reset(self):
        # 重置相机
        self.distance = 40.0
        self.angle_x = 30.0
        self.angle_y = 45.0
    
    def set_preset_view(self, preset):
        # 设置预设视角
        if preset == 1:  # 俯视图
            self.angle_x = 89.0
            self.angle_y = 0.0
        elif preset == 2:  # 侧视图
            self.angle_y = 90.0
        elif preset == 3:  # 默认视角
            self.angle_x = 30.0
            self.angle_y = 45.0
