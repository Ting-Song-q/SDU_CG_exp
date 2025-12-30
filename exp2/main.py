import glfw
from OpenGL.GL import *
import glm
import numpy as np
import math
import random

from shader import Shader
from sphere import create_sphere_vao
from ring import create_ring_vao
from texture_loader import load_texture
from camera import Camera
from celestial_body import CelestialBody

WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
ASTEROID_COUNT = 1000

class SolarSystem:
    def __init__(self):
        self.window = None
        self.camera = Camera() 
        self.speed_multiplier = 0.50
        self.paused = False
        self.orbit_color = glm.vec3(0.3, 0.6, 0.8) 
        
        # 天体列表
        self.celestial_bodies = []
        self.sun = None
        
        # 渲染资源
        self.sphere_vao = None
        self.sphere_index_count = 0
        self.ring_vao = None
        self.ring_index_count = 0
        
        self.celestial_shader = None
        self.orbit_shader = None
        self.background_shader = None
        self.background_vao = None
        self.background_texture = None
        
        self.asteroids = []
        self.asteroid_orbit_angle = 0.0
        self.last_frame = 0.0
        self.delta_time = 0.0
        
        # FPS计数
        self.frame_count = 0
        self.last_fps_time = 0.0
        
        # 轨道VAO缓存
        self.orbit_vaos = {}
    
    def init_glfw(self):
        if not glfw.init():
            raise Exception("GLFW初始化失败")
        
        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)
        glfw.window_hint(glfw.SAMPLES, 4)
        
        self.window = glfw.create_window(WINDOW_WIDTH, WINDOW_HEIGHT, 
                                         "太阳系模拟 - Solar System", None, None)
        glfw.make_context_current(self.window)
        glfw.set_framebuffer_size_callback(self.window, self.framebuffer_size_callback)
        glfw.set_cursor_pos_callback(self.window, self.mouse_callback)
        glfw.set_mouse_button_callback(self.window, self.mouse_button_callback)
        glfw.set_scroll_callback(self.window, self.scroll_callback)
        glfw.set_key_callback(self.window, self.key_callback)
        print("GLFW初始化成功")
    
    def init_opengl(self):
        glEnable(GL_DEPTH_TEST)
        glEnable(GL_MULTISAMPLE)
        glClearColor(0.0, 0.0, 0.0, 1.0)
        print("OpenGL初始化成功")
    
    def load_shaders(self):
        self.celestial_shader = Shader.from_files(
            'shaders/celestial.vert',
            'shaders/celestial.frag'
        )
        
        self.orbit_shader = Shader.from_files(
            'shaders/orbit.vert',
            'shaders/orbit.frag'
        )
        
        self.background_shader = Shader.from_files(
            'shaders/background.vert',
            'shaders/background.frag'
        )
        
        print("着色器加载成功")
    
    def create_geometry(self):
        self.sphere_vao, _, _, self.sphere_index_count = create_sphere_vao(1.0, 36, 18)
        self.ring_vao, _, _, self.ring_index_count = create_ring_vao(1.2, 2.0, 100)
        self.create_background_quad()
        print("几何体创建成功")
    
    def create_background_quad(self):
        vertices = np.array([
            -1.0,  1.0,  0.0, 1.0,
            -1.0, -1.0,  0.0, 0.0,
             1.0, -1.0,  1.0, 0.0,
            
            -1.0,  1.0,  0.0, 1.0,
             1.0, -1.0,  1.0, 0.0,
             1.0,  1.0,  1.0, 1.0
        ], dtype=np.float32)
        
        self.background_vao = glGenVertexArrays(1)
        vbo = glGenBuffers(1)
        
        glBindVertexArray(self.background_vao)
        glBindBuffer(GL_ARRAY_BUFFER, vbo)
        glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)
        
        glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, 4 * 4, ctypes.c_void_p(0))
        glEnableVertexAttribArray(0)
        
        glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, 4 * 4, ctypes.c_void_p(2 * 4))
        glEnableVertexAttribArray(1)
        
        glBindVertexArray(0)
    
    def load_textures(self):
        textures = {
            'sun': load_texture('textures/sun.jpg'),
            'mercury': load_texture('textures/mercury.jpg'),
            'venus': load_texture('textures/venus.jpg'),
            'earth': load_texture('textures/earth.jpg'),
            'moon': load_texture('textures/moon.jpg'),
            'mars': load_texture('textures/mars.jpg'),
            'jupiter': load_texture('textures/jupiter.jpg'),
            'saturn': load_texture('textures/saturn.jpg'),
            'uranus': load_texture('textures/uranus.jpg'),
            'neptune': load_texture('textures/neptune.jpg'),
            'asteroid': load_texture('textures/asteroid.jpg'),
        }
        
        self.background_texture = load_texture('textures/space.jpg')
        return textures
    
    def create_solar_system(self):
        textures = self.load_textures()
        self.sun = CelestialBody(
            "Sun", 2.7, 0.0, 0.0, 0.15,
            textures['sun'], (1.0, 1.0, 0.0)
        )
        # 水星
        mercury = CelestialBody(
            "Mercury", 0.3, 4.0, 1.5, 0.003,
            textures['mercury'], (0.7, 0.7, 0.7)
        )
        # 金星
        venus = CelestialBody(
            "Venus", 0.4, 5.0, 1.7, 0.0018,
            textures['venus'], (0.9, 0.7, 0.4)
        )
        # 地球
        earth = CelestialBody(
            "Earth", 0.5, 6.0, 1.6, 0.456,
            textures['earth'], (0.2, 0.5, 1.0)
        )
        # 月球
        moon = CelestialBody(
            "Moon", 0.1, 0.8, 1.6, 0.456,
            textures['moon'], (0.8, 0.8, 0.8)
        )
        earth.add_child(moon)
        
        # 火星
        mars = CelestialBody(
            "Mars", 0.5, 7.5, 1.5, 0.24,
            textures['mars'], (0.8, 0.3, 0.2)
        )
        
        # 木星
        # jupiter = CelestialBody(
        #     "Jupiter", 1.4, 11.5, 1.4, 12.7,
        #     textures['jupiter'], (0.8, 0.7, 0.6)
        # )
        jupiter = CelestialBody(
            "Jupiter", 1.4, 11.5, 1.4, 12.7,
            textures['jupiter'], (0.8, 0.7, 0.6)
        )

        # 土星  
        saturn = CelestialBody(
            "Saturn", 1.0, 15.0, 1.3, 10.3,
            textures['saturn'], (0.9, 0.8, 0.6)
        )

        # 添加土星环（使用纯色或纹理）
        saturn.add_ring({
            'inner_radius': 1.2,
            'outer_radius': 2.0,
            'texture_id': 0 
        })
        
        # 天王星
        # uranus = CelestialBody(
        #     "Uranus", 0.8, 16.0, 1.2, 2.6,
        #     textures['uranus'], (0.5, 0.8, 0.9)
        # )
        uranus = CelestialBody(
            "Uranus", 0.8, 18.0, 1.2, 2.6,
            textures['uranus'], (0.5, 0.8, 0.9)
        )
        
        # 海王星
        # neptune = CelestialBody(
        #     "Neptune", 0.7, 18.0, 1.1, 2.7,
        #     textures['neptune'], (0.3, 0.4, 0.9)
        # )
        neptune = CelestialBody(
            "Neptune", 0.7, 20, 1.1, 2.7,
            textures['neptune'], (0.3, 0.4, 0.9)
        )
        
        self.celestial_bodies = [
            self.sun, mercury, venus, earth, mars,
            jupiter, saturn, uranus, neptune
        ]
        
        self.create_asteroid_belt(textures['asteroid'])
        
        print("太阳系创建成功")
    
    def create_asteroid_belt(self, texture_id):
        """创建小行星带（在xy平面上，z方向有小偏移）"""
        for _ in range(ASTEROID_COUNT):
            asteroid = {
                'radius': random.uniform(8.5, 10.0),
                'angle': random.uniform(0, 360),
                'z': random.uniform(-0.5, 0.5),
                'size': random.uniform(0.02, 0.08),
                'rotation_speed': random.uniform(0.3, 1.5),
                'rotation_angle': random.uniform(0, 360),
                'texture_id': texture_id
            }
            self.asteroids.append(asteroid)
    
    def create_orbit_vao(self, radius, segments=100):
        vertices = []
        for i in range(segments + 1):
            angle = 2.0 * math.pi * i / segments
            x = radius * math.cos(angle)
            y = radius * math.sin(angle)
            z = 0.0  # 轨道在xy平面上
            vertices.extend([x, y, z])
        vertices = np.array(vertices, dtype=np.float32)
        
        vao = glGenVertexArrays(1)
        vbo = glGenBuffers(1)
        
        glBindVertexArray(vao)
        glBindBuffer(GL_ARRAY_BUFFER, vbo)
        glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)
        
        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 3 * 4, ctypes.c_void_p(0))
        glEnableVertexAttribArray(0)
        glBindVertexArray(0)

        return vao, segments + 1
    
    def process_input(self):
        if glfw.get_key(self.window, glfw.KEY_ESCAPE) == glfw.PRESS:
            glfw.set_window_should_close(self.window, True)
        if glfw.get_key(self.window, glfw.KEY_UP) == glfw.PRESS:
            self.speed_multiplier = min(5.0, self.speed_multiplier + 0.01)
        if glfw.get_key(self.window, glfw.KEY_DOWN) == glfw.PRESS:
            self.speed_multiplier = max(0.0, self.speed_multiplier - 0.01)
        if glfw.get_key(self.window, glfw.KEY_Z) == glfw.PRESS:
            self.camera.distance = min(100.0, self.camera.distance + 0.5)
        if glfw.get_key(self.window, glfw.KEY_X) == glfw.PRESS:
            self.camera.distance = max(10.0, self.camera.distance - 0.5)
    
    def update(self):
        current_frame = glfw.get_time()
        self.delta_time = current_frame - self.last_frame
        self.last_frame = current_frame
        
        self.frame_count += 1
        if current_frame - self.last_fps_time >= 1.0:
            print(f"FPS: {self.frame_count} | Speed: {self.speed_multiplier:.2f}x")
            self.frame_count = 0
            self.last_fps_time = current_frame
        
        if not self.paused:
            for body in self.celestial_bodies:
                body.update(self.delta_time * 10, self.speed_multiplier)
            
            self.asteroid_orbit_angle += +0.3 * self.delta_time * 10 * self.speed_multiplier
            for asteroid in self.asteroids:
                asteroid['rotation_angle'] += asteroid['rotation_speed'] * self.delta_time * 10 * self.speed_multiplier
    
    def render(self):
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        
        self.render_background()
        projection = glm.perspective(glm.radians(45.0), WINDOW_WIDTH / WINDOW_HEIGHT, 0.1, 100.0)
        view = self.camera.get_view_matrix()
        
        self.render_orbits(projection, view)
        self.render_celestial_bodies(projection, view)
        self.render_asteroids(projection, view)
    
    def render_background(self):
        glDisable(GL_DEPTH_TEST)
        
        self.background_shader.use()
        
        glActiveTexture(GL_TEXTURE0)
        glBindTexture(GL_TEXTURE_2D, self.background_texture)
        self.background_shader.set_int("backgroundTexture", 0)
        
        glBindVertexArray(self.background_vao)
        glDrawArrays(GL_TRIANGLES, 0, 6)
        
        glEnable(GL_DEPTH_TEST)
    
    def render_orbits(self, projection, view):
        self.orbit_shader.use()
        self.orbit_shader.set_mat4("projection", glm.value_ptr(projection))
        self.orbit_shader.set_mat4("view", glm.value_ptr(view))
        
        if not self.orbit_vaos:
            for body in self.celestial_bodies:
                if body.orbit_radius > 0:
                    self.orbit_vaos[body.name] = self.create_orbit_vao(body.orbit_radius)
        
        for body in self.celestial_bodies:
            if body.orbit_radius > 0:
                vao, count = self.orbit_vaos[body.name]
                
                model = glm.mat4(1.0)
                self.orbit_shader.set_mat4("model", glm.value_ptr(model))
                self.orbit_shader.set_vec3("orbitColor", glm.value_ptr(self.orbit_color))
                
                glBindVertexArray(vao)
                glDrawArrays(GL_LINE_LOOP, 0, count)

    def render_celestial_bodies(self, projection, view):
        """绘制天体"""
        self.celestial_shader.use()
        self.celestial_shader.set_mat4("projection", glm.value_ptr(projection))
        self.celestial_shader.set_mat4("view", glm.value_ptr(view))
        
        for body in self.celestial_bodies:
            body.draw(self.celestial_shader, self.sphere_vao, self.sphere_index_count,
                     ring_vao=self.ring_vao, ring_index_count=self.ring_index_count)
    
    def render_asteroids(self, projection, view):
        """绘制小行星带（在xy平面上）"""
        self.celestial_shader.use()
        
        for asteroid in self.asteroids:
            current_angle = math.radians(self.asteroid_orbit_angle + asteroid['angle'])
            x = asteroid['radius'] * math.cos(current_angle)
            y = asteroid['radius'] * math.sin(current_angle)
            z = asteroid['z']  # z方向的小偏移
            
            model = glm.mat4(1.0)
            model = glm.translate(model, glm.vec3(x, y, z))
            model = glm.rotate(model, glm.radians(asteroid['rotation_angle']), 
                             glm.vec3(0.3, 0.6, 0.8))  # 绕z轴旋转
            model = glm.scale(model, glm.vec3(asteroid['size']))
            
            self.celestial_shader.set_mat4("model", glm.value_ptr(model))
            self.celestial_shader.set_vec3("objectColor", glm.value_ptr(glm.vec3(0.3, 0.6, 0.8)))
            
            if asteroid['texture_id'] > 0:
                glActiveTexture(GL_TEXTURE0)
                glBindTexture(GL_TEXTURE_2D, asteroid['texture_id'])
                self.celestial_shader.set_int("useTexture", 1)
            else:
                self.celestial_shader.set_int("useTexture", 0)
            
            glBindVertexArray(self.sphere_vao)
            glDrawElements(GL_TRIANGLES, self.sphere_index_count, GL_UNSIGNED_INT, None)
    
    def run(self):
        """主循环"""
        self.print_controls()
        
        while not glfw.window_should_close(self.window):
            self.process_input()
            self.update()
            self.render()
            
            glfw.swap_buffers(self.window)
            glfw.poll_events()
        
        self.cleanup()
    
    def cleanup(self):
        """清理资源"""
        glfw.terminate()
        print("✓ 程序退出")
    
    def print_controls(self):
        """打印控制说明"""
        print("" + "="*50)
        print("太阳系模拟控制说明")
        print("="*50)
        print("鼠标左键拖拽: 旋转视角")
        print("鼠标滚轮: 缩放视图")
        print("↑/↓ 方向键: 加速/减速")
        print("Z/X 键: 拉远/拉近视角")
        print("空格键: 暂停/继续")
        print("R 键: 重置视角")
        print("1/2/3 键: 切换预设视角")
        print("ESC 键: 退出程序")
        print("="*50 + "")
    
    # 回调函数
    def framebuffer_size_callback(self, window, width, height):
        glViewport(0, 0, width, height)
    
    def mouse_callback(self, window, xpos, ypos):
        self.camera.process_mouse_movement(xpos, ypos)
    
    def mouse_button_callback(self, window, button, action, mods):
        self.camera.process_mouse_button(button, action)
    
    def scroll_callback(self, window, xoffset, yoffset):
        self.camera.process_scroll(yoffset)
    
    def key_callback(self, window, key, scancode, action, mods):
        if action == glfw.PRESS:
            if key == glfw.KEY_SPACE:
                self.paused = not self.paused
                print(f"{'⏸ 暂停' if self.paused else '▶ 继续'}")
            elif key == glfw.KEY_R:
                self.camera.reset()
                print("🔄 视角已重置")
            elif key == glfw.KEY_1:
                self.camera.set_preset_view(1)
                print("📐 切换到俯视图")
            elif key == glfw.KEY_2:
                self.camera.set_preset_view(2)
                print("📐 切换到侧视图")
            elif key == glfw.KEY_3:
                self.camera.set_preset_view(3)
                print("📐 切换到默认视角")


def main():
    app = SolarSystem()
    app.init_glfw()
    app.init_opengl()
    app.load_shaders()
    app.create_geometry()
    app.create_solar_system()
    app.run()


if __name__ == "__main__":
    main()
