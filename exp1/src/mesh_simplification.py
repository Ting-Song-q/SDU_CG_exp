# 网格简化，QEM算法

import trimesh
import pymeshlab
import numpy as np
import heapq
from collections import defaultdict

class Vertex:
    def __init__(self, index, position):
        self.index = index
        self.position = position
        self.Q = np.zeros((4, 4))
        self.face = []

class Face:
    def __init__(self, index, vertices):
        self.index = index
        self.vertices = vertices
        self.plane_eq = None

class MeshSimplifier:
    def __init__(self, mesh):
        self.mesh = mesh

    def QEM(self, target=None, method=''):
        print("正在执行QEM算法...")
        if target is None:
            target = int(len(self.mesh.vertices) * 0.5)
        if method == 'package':
            target_face = int(target * 2)
            return self.QEMWithPackage(target_face)
        else:
            return self.QEMByMyself(target)

    def QEMWithPackage(self, target=None):
        ms = pymeshlab.MeshSet()
        pm_mesh = pymeshlab.Mesh(self.mesh.vertices, self.mesh.faces)
        ms.add_mesh(pm_mesh)
        ms.apply_filter(
        'meshing_decimation_quadric_edge_collapse',
        targetfacenum=target,
        preserveboundary=True,      # 保持边界
        preservenormal=True,         # 保持法线方向
        preservetopology=True,       # 保持拓扑结构
        optimalplacement=True,       # 最优顶点放置
        planarquadric=True          # 平面二次误差
        )
        simplified = ms.current_mesh()
        vertices = simplified.vertex_matrix()
        faces = simplified.face_matrix()
        return vertices, faces

    def QEMByMyself(self, target=None):
        # 创建顶点和面对象
        vertices_data = self.mesh.vertices.copy()
        faces_data = self.mesh.faces.copy()
        n_ver = len(vertices_data)
        n_faces = len(faces_data)

        vertices = [Vertex(i, vertices_data[i].copy()) for i in range(n_ver)] 
        faces = [Face(i, faces_data[i].copy()) for i in range(n_faces)] 

        for face in faces:
            for vi in face.vertices:
                vertices[vi].face.append(face.index)
        
        # 三角平面方程
        def cal_plane_eq(v0, v1, v2):
            normal = np.cross(v1 - v0, v2 - v0)
            length = np.linalg.norm(normal)
            if length == 0:
                return None
            normal = normal / length
            d = -np.dot(normal, v0)
            return np.array([normal[0], normal[1], normal[2], d])

        # Q矩阵计算
        def cal_Q_matrix(plane_eq):
            p = plane_eq.reshape(4, 1)
            Q = p @ p.T
            return Q

        valid_faces = set(range(n_faces))

        for face in faces:
            v_indices = face.vertices
            v1, v2, v3 = [vertices[i].position for i in v_indices]
            plane_eq = cal_plane_eq(v1, v2, v3)
            if plane_eq is None:
                valid_faces.discard(face.index)
                continue
            face.plane_eq = plane_eq
            Q = cal_Q_matrix(plane_eq)
        
            for v_idx in v_indices:
                vertices[v_idx].Q += Q
        
        # 边集合
        edges = set()
        edge_to_faces = defaultdict(set)
        for face_id in valid_faces:
            face = faces[face_id]
            v_indices = face.vertices
            for i in range(3):
                v1 = v_indices[i]
                v2 = v_indices[(i + 1) % 3]
                edge = tuple(sorted((v1, v2)))
                edges.add(edge)
                edge_to_faces[edge].add(face_id)

        # error计算
        def cal_error(v1_idx,v2_idx):
            Q = vertices[v1_idx].Q + vertices[v2_idx].Q
            A = Q.copy()
            A[3, :] = np.array([0, 0, 0, 1], dtype=np.float64)
            b = np.array([0, 0, 0, 1])
            # 防止矩阵奇异
            try:
                v_optimal = np.linalg.solve(A, b)
                v_new = v_optimal[:3]
            except np.linalg.LinAlgError:
                v_new = (vertices[v1_idx].position + vertices[v2_idx].position) / 2
        
            v_homogeneous = np.append(v_new, 1)
            error = v_homogeneous @ Q @ v_homogeneous

            return abs(error), v_new

        # 构建优先队列
        edge_heap = []
        edge_info = {}
        for edge in edges:
            v1_idx, v2_idx = edge
            error, v_new = cal_error(v1_idx, v2_idx)
            heap_entry = [error, edge, v_new]
            heapq.heappush(edge_heap, heap_entry)
            edge_info[edge] = heap_entry
            
        # 开始简化，迭代到目标顶点数
        valid_vertices = set(range(n_ver))
        vertex_mapping = {i: i for i in range(n_ver)}
        removed_faces = set()

        while len(valid_vertices) > target:
            error, edge, v_new = heapq.heappop(edge_heap)
            v1, v2 = edge
            if v1 not in valid_vertices or v2 not in valid_vertices:
                continue
            # vertices_data[v1] = v_new
            # vertices[v1].position = v_new
            # vertices[v1].Q += vertices[v2].Q
            vertices[v1].position = v_new.copy()
            vertices_data[v1] = v_new.copy() 
            vertices[v1].Q += vertices[v2].Q

            valid_vertices.remove(v2)
            vertex_mapping[v2] = v1

            affected_faces = set(vertices[v1].face) | set(vertices[v2].face)
            new_v1_faces = []

            for face_idx in affected_faces:
                if face_idx in removed_faces:
                    continue
                
                face = faces[face_idx]
                old_vertices = face.vertices.copy()
                new_vertices = [v1 if v == v2 else v for v in old_vertices]

                if len(set(new_vertices)) < 3:
                    removed_faces.add(face_idx)
                    for v_idx in old_vertices:
                        if face_idx in vertices[v_idx].face:
                            vertices[v_idx].face.remove(face_idx)
                else:
                    face.vertices = np.array(new_vertices)
                    new_v1_faces.append(face_idx)
            vertices[v1].face = new_v1_faces
            vertices[v2].face = []
            neighbors = set()
            for face_idx in vertices[v1].face:
                if face_idx not in removed_faces:
                    for v_idx in faces[face_idx].vertices:
                        if v_idx != v1 and v_idx in valid_vertices:
                            neighbors.add(v_idx)

            for neighbor in neighbors:
                edge = tuple(sorted([v1, neighbor]))
                cost, v_new = cal_error(v1, neighbor)
                heap_entry = [cost, edge, v_new]
                heapq.heappush(edge_heap, heap_entry)
                edge_info[edge] = heap_entry
        
        # 构建简化后的网格
        new_faces = []
        for face_idx in valid_faces:
            if face_idx not in removed_faces:
                new_faces.append(faces[face_idx].vertices)
        used_vertices = set()   
        for face in new_faces:
            used_vertices.update(face)
        old_to_new = {old_idx: new_idx for new_idx, old_idx in enumerate(sorted(used_vertices))}
        new_vertices = np.array([vertices_data[old_idx] for old_idx in sorted(used_vertices)])
        new_faces = np.array([[old_to_new[v] for v in face] for face in new_faces])
        return new_vertices, new_faces