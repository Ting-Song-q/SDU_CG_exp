from OpenGL.GL import *
import glm

class Shader:
    def __init__(self, vertex_src, fragment_src):
        """初始化着色器程序"""
        self.program = self.compile_shader(vertex_src, fragment_src)
    
    @staticmethod
    def from_files(vertex_path, fragment_path):
        """从文件加载着色器"""
        with open(vertex_path, 'r', encoding='utf-8') as f:
            vertex_src = f.read()
        
        with open(fragment_path, 'r', encoding='utf-8') as f:
            fragment_src = f.read()
        
        return Shader(vertex_src, fragment_src)
    
    def compile_shader(self, vertex_src, fragment_src):
        # 编译顶点着色器
        vertex_shader = glCreateShader(GL_VERTEX_SHADER)
        glShaderSource(vertex_shader, vertex_src)
        glCompileShader(vertex_shader)
        
        if not glGetShaderiv(vertex_shader, GL_COMPILE_STATUS):
            error = glGetShaderInfoLog(vertex_shader).decode()
            raise RuntimeError(f"顶点着色器编译失败:\n{error}")
        
        # 编译片段着色器
        fragment_shader = glCreateShader(GL_FRAGMENT_SHADER)
        glShaderSource(fragment_shader, fragment_src)
        glCompileShader(fragment_shader)
        
        if not glGetShaderiv(fragment_shader, GL_COMPILE_STATUS):
            error = glGetShaderInfoLog(fragment_shader).decode()
            raise RuntimeError(f"片段着色器编译失败:{error}")
        
        # 链接着色器程序
        program = glCreateProgram()
        glAttachShader(program, vertex_shader)
        glAttachShader(program, fragment_shader)
        glLinkProgram(program)
        
        if not glGetProgramiv(program, GL_LINK_STATUS):
            error = glGetProgramInfoLog(program).decode()
            raise RuntimeError(f"着色器程序链接失败:{error}")
        
        # 清理
        glDeleteShader(vertex_shader)
        glDeleteShader(fragment_shader)
        
        return program
    
    def use(self):
        """使用着色器程序"""
        glUseProgram(self.program)
    
    def set_mat4(self, name, matrix):
        """设置mat4类型uniform"""
        location = glGetUniformLocation(self.program, name)
        if location != -1:
            glUniformMatrix4fv(location, 1, GL_FALSE, matrix)
    
    def set_vec3(self, name, value):
        """设置vec3类型uniform"""
        location = glGetUniformLocation(self.program, name)
        if location != -1:
            if isinstance(value, glm.vec3):
                glUniform3fv(location, 1, glm.value_ptr(value))
            else:
                glUniform3fv(location, 1, value)
    
    def set_float(self, name, value):
        """设置float类型uniform"""
        location = glGetUniformLocation(self.program, name)
        if location != -1:
            glUniform1f(location, value)
    
    def set_int(self, name, value):
        """设置int类型uniform"""
        location = glGetUniformLocation(self.program, name)
        if location != -1:
            glUniform1i(location, value)
    
    def delete(self):
        """删除着色器程序"""
        glDeleteProgram(self.program)
