# 山东大学计算机图形学实验
1. Mesh processing
2. Solar system

## requirements
python==3.10<br>
![alt text](image.png)

## Mesh Processing
### 实现细节
网格处理实验部分，我实现了网格简化（QEM简化算法）、网格平滑（Laplacian平滑算法）、网格细分（Loop细分算法）三种功能<br>
考虑到python各类库的功能可以直接调用这些算法，但是这样无法体现我个人对算法的理解与实现<br>
于是我在每种算法的实现下，都进行了两种实现，分别是调用库的实现以及个人编码对算法的实现
### 运行
```bash
cd \exp1\src
python main.py
```

## Solar system
### 实现细节
利用仿射变换、纹理映射、光栅化绘制、交互式控制等方法进行实现
### 运行
```bash
cd exp2
python main.py 
```

## AI使用情况
在Mesh Processing实验的可视化界面的展示有AI辅助
实验代码的部分bug修改有AI辅助
