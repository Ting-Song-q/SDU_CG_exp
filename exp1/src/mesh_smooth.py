# 网格平滑 Laplacian算法
import numpy as np
import pymeshlab
class MeshSmoother:
    def __init__(self, mesh):
        self.mesh = mesh

    def Laplacian(self, iterations, lambda_factor=0.5, method=''):
        print("正在执行Laplacian平滑算法...")
        if method == 'package':
            return self.LaplacianWithPackage(iterations, lambda_factor)
        else:
            return self.LaplacianByMyself(iterations, lambda_factor)
    
    def LaplacianWithPackage(self, iterations, lambda_factor):
        ms = pymeshlab.MeshSet()
        pm_mesh = pymeshlab.Mesh(self.mesh.vertices, self.mesh.faces)
        ms.add_mesh(pm_mesh)
        ms.apply_filter('apply_coord_laplacian_smoothing_scale_dependent', stepsmoothnum =iterations, delta=pymeshlab.PercentageValue(lambda_factor))
        params = ms.filter_parameter_values('apply_coord_laplacian_smoothing_scale_dependent')
        print(params)
        smoothed = ms.current_mesh()
        vertices = smoothed.vertex_matrix()
        faces = smoothed.face_matrix()
        return vertices, faces

    def LaplacianByMyself(self, iterations, lambda_factor):
        vertices = self.mesh.vertices.copy().astype(np.float64)
        faces = self.mesh.faces.copy()

        vertex_neighbors = {i: set() for i in range(len(vertices))}

        # 遍历所有面，收集每个顶点的邻居
        for face in faces:
            for i in range(3):
                v0 = face[i]
                v1 = face[(i + 1) % 3]
                v2 = face[(i + 2) % 3]
                vertex_neighbors[v0].add(v1)
                vertex_neighbors[v0].add(v2)
                
         # 识别边界顶点
        boundary_vertices = set()
        edge_count = {}
        for face in faces:
            for i in range(3):
                v1, v2 = face[i], face[(i + 1) % 3]
                edge = tuple(sorted([v1, v2]))
                edge_count[edge] = edge_count.get(edge, 0) + 1
        for edge, count in edge_count.items():
            if count == 1:  # 边界边
                boundary_vertices.add(edge[0])
                boundary_vertices.add(edge[1])

        # 迭代平滑
        for iter_idx in range(iterations):
            new_vertices = vertices.copy()
            
            for i in range(len(vertices)):
                neighbors = list(vertex_neighbors[i])
                
                if len(neighbors) == 0:
                    continue  # 孤立顶点跳过
                
                # 计算邻居顶点的平均位置
                neighbor_positions = vertices[neighbors]
                laplacian_vector = np.mean(neighbor_positions, axis=0) - vertices[i]
                
                # 应用Laplacian平滑
                # 对边界顶点可以选择不平滑或使用更小的lambda
                if i in boundary_vertices:
                    # 边界顶点使用较小的平滑因子或不平滑
                    new_vertices[i] = vertices[i] + 0.1 * lambda_factor * laplacian_vector
                else:
                    new_vertices[i] = vertices[i] + lambda_factor * laplacian_vector
            
            vertices = new_vertices
            
            if (iter_idx + 1) % 10 == 0 or iter_idx == iterations - 1:
                print(f"  完成迭代 {iter_idx + 1}/{iterations}")
        
        print("Laplacian平滑完成！")
        return vertices, faces