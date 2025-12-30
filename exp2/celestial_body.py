import glm
from OpenGL.GL import *

class CelestialBody:
    def __init__(self, name, radius, orbit_radius, orbit_speed, rotation_speed, texture_id, color=(1.0, 1.0, 1.0)):
        self.name = name
        self.radius = radius
        self.orbit_radius = orbit_radius
        self.orbit_speed = orbit_speed
        self.rotation_speed = rotation_speed
        self.texture_id = texture_id
        self.color = glm.vec3(*color)
        
        self.orbit_angle = 0.0
        self.rotation_angle = 0.0
        self.children = []
        self.ring = None 
    
    def update(self, delta_time, speed_multiplier=1.0):
        self.orbit_angle += self.orbit_speed * delta_time * speed_multiplier
        self.rotation_angle += self.rotation_speed * delta_time * speed_multiplier
        
        # 更新子天体
        for child in self.children:
            child.update(delta_time, speed_multiplier)
    
    def get_model_matrix(self, parent_matrix=None):
        """获取模型矩阵"""
        model = glm.mat4(1.0)
        
        if parent_matrix is not None:
            model = parent_matrix
        
        # 公转
        model = glm.rotate(model, glm.radians(self.orbit_angle), glm.vec3(0.0, 0.0, 1.0))
        model = glm.translate(model, glm.vec3(self.orbit_radius, 0.0, 0.0))
        # 自转
        model = glm.rotate(model, glm.radians(self.rotation_angle), glm.vec3(0.0, 0.0, 1.0))
        # 缩放
        model = glm.scale(model, glm.vec3(self.radius))
        
        return model
    
    def add_child(self, child):
        self.children.append(child)

    def add_ring(self, ring_data):
        self.ring = ring_data
    
    def draw(self, shader, vao, index_count, parent_matrix=None, ring_vao=None, ring_index_count=0):
        if parent_matrix is None:
            parent_matrix = glm.mat4(1.0)
        
        # 公转、位置
        orbit_matrix = glm.rotate(parent_matrix, glm.radians(self.orbit_angle), glm.vec3(0.0, 0.0, 1.0))
        orbit_matrix = glm.translate(orbit_matrix, glm.vec3(self.orbit_radius, 0.0, 0.0))
        
        # 自转、缩放
        model = glm.rotate(orbit_matrix, glm.radians(self.rotation_angle), glm.vec3(0.0, 0.0, 1.0))
        model = glm.scale(model, glm.vec3(self.radius))

        shader.set_mat4("model", glm.value_ptr(model))
        shader.set_vec3("objectColor", glm.value_ptr(self.color))
        
        # 绑定纹理
        if self.texture_id > 0:
            glActiveTexture(GL_TEXTURE0)
            glBindTexture(GL_TEXTURE_2D, self.texture_id)
            shader.set_int("useTexture", 1)
        else:
            shader.set_int("useTexture", 0)
        
        glBindVertexArray(vao)
        glDrawElements(GL_TRIANGLES, index_count, GL_UNSIGNED_INT, None)

        # 土星环
        if self.ring and ring_vao and ring_index_count > 0:

            ring_model = glm.rotate(orbit_matrix, glm.radians(self.rotation_angle), glm.vec3(0.0, 0.0, 1.0))
            ring_model = glm.rotate(ring_model, glm.radians(-20.0), glm.vec3(1.0, 0.0, 0.0))
            ring_model = glm.scale(ring_model, glm.vec3(self.radius))
            
            shader.set_mat4("model", glm.value_ptr(ring_model))
            if self.ring['texture_id'] > 0:
                glActiveTexture(GL_TEXTURE0)
                glBindTexture(GL_TEXTURE_2D, self.ring['texture_id'])
                shader.set_int("useTexture", 1)
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
            glDepthMask(GL_FALSE)
            
            glBindVertexArray(ring_vao)
            glDrawElements(GL_TRIANGLES, ring_index_count, GL_UNSIGNED_INT, None)

            glDepthMask(GL_TRUE)
            glDisable(GL_BLEND)
        
        # 绘制月球
        for child in self.children:
            child.draw(shader, vao, index_count, orbit_matrix, ring_vao, ring_index_count)
