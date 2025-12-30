# 网格细分 Loop算法
import numpy as np
import pymeshlab

class MeshSubdivision:
    def __init__(self, mesh):
        self.mesh = mesh

    def Loop(self, iterations, method=''):
        print("正在执行Loop细分算法...")
        if method == 'package':
            return self.LoopWithPackage(iterations)
        else:
            return self.LoopByMyself(iterations)

    def LoopWithPackage(self, iterations):
        ms = pymeshlab.MeshSet()
        pm_mesh = pymeshlab.Mesh(self.mesh.vertices, self.mesh.faces)
        ms.add_mesh(pm_mesh)
        for _ in range(iterations):
            ms.apply_filter('meshing_surface_subdivision_loop', iterations = iterations)
        subdivided = ms.current_mesh()
        vertices = subdivided.vertex_matrix()
        faces = subdivided.face_matrix()
        return vertices, faces
                                 
    def LoopByMyself(self, iterations):
        vertices = self.mesh.vertices.copy()
        faces = self.mesh.faces.copy()

        for iteration in range(iterations):
            edges = {}
            edge_faces = {} 
            for face_idx, face in enumerate(faces):
                for i in range(3):
                    v1, v2 = face[i], face[(i + 1) % 3]
                    edge = tuple(sorted([v1, v2]))
                    if edge not in edge_faces:
                        edge_faces[edge] = []
                    edge_faces[edge].append(face_idx)
            
            # 新顶点计算
            edge_vertices = {} 
            new_edge_points = [] 
            
            for edge, adj_faces in edge_faces.items():
                v1, v2 = edge
                
                if len(adj_faces) == 2:  
                    opposite_vertices = []
                    for face_idx in adj_faces:
                        face = faces[face_idx]
                        for v in face:
                            if v != v1 and v != v2:
                                opposite_vertices.append(v)
                
                    new_vertex = (3/8 * (vertices[v1] + vertices[v2]) + 1/8 * (vertices[opposite_vertices[0]] + vertices[opposite_vertices[1]]))
                else:  
                    new_vertex = 0.5 * (vertices[v1] + vertices[v2])
            
                edge_vertices[edge] = len(vertices) + len(new_edge_points)
                new_edge_points.append(new_vertex)
            
            #更新原有顶点
            vertex_neighbors = {i: set() for i in range(len(vertices))}
            for face in faces:
                for i in range(3):
                    v1, v2 = face[i], face[(i + 1) % 3]
                    vertex_neighbors[v1].add(v2)
                    vertex_neighbors[v2].add(v1)
            
            boundary_vertices = set()
            for edge, adj_faces in edge_faces.items():
                if len(adj_faces) == 1:  
                    boundary_vertices.add(edge[0])
                    boundary_vertices.add(edge[1])
            
            updated_vertices = vertices.copy()
            for i in range(len(vertices)):
                neighbors = list(vertex_neighbors[i])
                n = len(neighbors)
                if n == 0: 
                    continue
                
                if i in boundary_vertices:
                    boundary_neighbors = [v for v in neighbors if tuple(sorted([i, v])) in edge_faces and len(edge_faces[tuple(sorted([i, v]))]) == 1]
                    if len(boundary_neighbors) == 2:
                        updated_vertices[i] = (1/8 * (vertices[boundary_neighbors[0]] + vertices[boundary_neighbors[1]]) + 3/4 * vertices[i])
                else:
                    beta = 1/n * (5/8 - (3/8 + 1/4 * np.cos(2 * np.pi / n))**2)
                    neighbor_sum = np.sum([vertices[j] for j in neighbors], axis=0)
                    updated_vertices[i] = (1 - n * beta) * vertices[i] + beta * neighbor_sum
            

            new_vertices = np.vstack([updated_vertices, np.array(new_edge_points)])
            
            #新的面
            new_faces = []
            for face in faces:
                v0, v1, v2 = face
                
                # 获取三条边的中点索引
                e01 = edge_vertices[tuple(sorted([v0, v1]))]
                e12 = edge_vertices[tuple(sorted([v1, v2]))]
                e20 = edge_vertices[tuple(sorted([v2, v0]))]
            
                new_faces.append([v0, e01, e20])
                new_faces.append([v1, e12, e01])
                new_faces.append([v2, e20, e12])
                new_faces.append([e01, e12, e20])
            
            vertices = new_vertices
            faces = np.array(new_faces)
            
            print(f"  顶点数: {len(vertices)}, 面数: {len(faces)}")
        
        return vertices, faces
