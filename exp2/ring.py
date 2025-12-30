import numpy as np
import math
from OpenGL.GL import *

def generate_ring(inner_radius=1.2, outer_radius=2.0, segments=100):
    """
    生成环形网格（在xy平面上，z=0）
    """
    vertices = []
    indices = []
    
    angle_step = 2 * math.pi / segments
    
    # 生成顶点
    for i in range(segments + 1):
        angle = i * angle_step
        cos_a = math.cos(angle)
        sin_a = math.sin(angle)
        
        # 内圈顶点（在xy平面上）
        x_inner = inner_radius * cos_a
        y_inner = inner_radius * sin_a
        
        # 外圈顶点
        x_outer = outer_radius * cos_a
        y_outer = outer_radius * sin_a
        
        # 法线向上（z轴正方向）
        nx, ny, nz = 0.0, 0.0, 1.0
        
        # 纹理坐标
        s = i / segments
        
        # 内圈（z=0）
        vertices.extend([x_inner, y_inner, 0.0, nx, ny, nz, s, 0.0])
        # 外圈（z=0）
        vertices.extend([x_outer, y_outer, 0.0, nx, ny, nz, s, 1.0])
    
    # 生成索引
    for i in range(segments):
        base = i * 2
        indices.extend([
            base, base + 1, base + 2,
            base + 1, base + 3, base + 2
        ])
    
    return np.array(vertices, dtype=np.float32), np.array(indices, dtype=np.uint32)

def create_ring_vao(inner_radius=1.2, outer_radius=2.0, segments=100):
    """创建环形VAO"""
    vertices, indices = generate_ring(inner_radius, outer_radius, segments)
    
    vao = glGenVertexArrays(1)
    vbo = glGenBuffers(1)
    ebo = glGenBuffers(1)
    
    glBindVertexArray(vao)
    
    glBindBuffer(GL_ARRAY_BUFFER, vbo)
    glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)
    
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ebo)
    glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices.nbytes, indices, GL_STATIC_DRAW)
    
    # 位置
    glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 8 * 4, ctypes.c_void_p(0))
    glEnableVertexAttribArray(0)
    
    # 法线
    glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, 8 * 4, ctypes.c_void_p(3 * 4))
    glEnableVertexAttribArray(1)
    
    # 纹理坐标
    glVertexAttribPointer(2, 2, GL_FLOAT, GL_FALSE, 8 * 4, ctypes.c_void_p(6 * 4))
    glEnableVertexAttribArray(2)
    
    glBindVertexArray(0)
    
    return vao, vbo, ebo, len(indices)
