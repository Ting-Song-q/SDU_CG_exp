"""
球体网格生成模块
"""
import numpy as np
import math
from OpenGL.GL import *

def generate_sphere(radius=1.0, sectors=36, stacks=18):
    vertices = []
    indices = []
    
    sector_step = 2 * math.pi / sectors
    stack_step = math.pi / stacks
    
    # 生成顶点
    for i in range(stacks + 1):
        stack_angle = math.pi / 2 - i * stack_step  # 从π/2到-π/2
        xy = radius * math.cos(stack_angle)
        z = radius * math.sin(stack_angle)
        
        for j in range(sectors + 1):
            sector_angle = j * sector_step  # 从0到2π
        
            x = xy * math.cos(sector_angle)
            y = xy * math.sin(sector_angle)
            nx = x / radius
            ny = y / radius
            nz = z / radius
            s = j / sectors
            t = i / stacks
            
            
            vertices.extend([x, y, z, nx, ny, nz, s, t])
    
    # 生成索引
    for i in range(stacks):
        k1 = i * (sectors + 1)
        k2 = k1 + sectors + 1
        
        for j in range(sectors):
            if i != 0:
                indices.extend([k1, k2, k1 + 1])
            
            if i != (stacks - 1):
                indices.extend([k1 + 1, k2, k2 + 1])
            
            k1 += 1
            k2 += 1
    
    return np.array(vertices, dtype=np.float32), np.array(indices, dtype=np.uint32)


def create_sphere_vao(radius=1.0, sectors=36, stacks=18):
    
    vertices, indices = generate_sphere(radius, sectors, stacks)
    
    # 创建VAO
    vao = glGenVertexArrays(1)
    vbo = glGenBuffers(1)
    ebo = glGenBuffers(1)
    
    glBindVertexArray(vao)
    
    # VBO
    glBindBuffer(GL_ARRAY_BUFFER, vbo)
    glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)
    
    # EBO
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ebo)
    glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices.nbytes, indices, GL_STATIC_DRAW)
    
    # 位置属性
    glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 8 * 4, ctypes.c_void_p(0))
    glEnableVertexAttribArray(0)
    
    # 法线属性
    glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, 8 * 4, ctypes.c_void_p(3 * 4))
    glEnableVertexAttribArray(1)
    
    # 纹理坐标属性
    glVertexAttribPointer(2, 2, GL_FLOAT, GL_FALSE, 8 * 4, ctypes.c_void_p(6 * 4))
    glEnableVertexAttribArray(2)
    
    glBindVertexArray(0)
    
    return vao, vbo, ebo, len(indices)
