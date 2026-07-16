import pygame
from pygame.locals import *
from OpenGL.GL import *
import numpy as np
import math

import config
from engine.window import WindowContext
from engine.shader_loader import load_shaders
from engine.data_texture import DataTexture
from simulation.gis_loader import load_terrain_data
from simulation.thermodynamics import Thermodynamics

# Función matemática para generar matriz de perspectiva sin librerías extra
def perspective(fov, aspect, near, far):
    f = 1.0 / math.tan(math.radians(fov) / 2.0)
    mat = np.zeros((4, 4), dtype=np.float32)
    mat[0, 0] = f / aspect
    mat[1, 1] = f
    mat[2, 2] = (far + near) / (near - far)
    mat[2, 3] = (2.0 * far * near) / (near - far) # Z-translation
    mat[3, 2] = -1.0 # W-component
    return mat

def build_terrain_mesh(vertices, normals, uvs, indices):
    vao = glGenVertexArrays(1)
    glBindVertexArray(vao)

    # VBO 1: Vértices (Posiciones)
    vbo_pos = glGenBuffers(1)
    glBindBuffer(GL_ARRAY_BUFFER, vbo_pos)
    glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)
    glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 0, ctypes.c_void_p(0))
    glEnableVertexAttribArray(0)

    # VBO 2: Normales
    vbo_norm = glGenBuffers(1)
    glBindBuffer(GL_ARRAY_BUFFER, vbo_norm)
    glBufferData(GL_ARRAY_BUFFER, normals.nbytes, normals, GL_STATIC_DRAW)
    glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, 0, ctypes.c_void_p(0))
    glEnableVertexAttribArray(1)

    # VBO 3: Texturas (UVs)
    vbo_uv = glGenBuffers(1)
    glBindBuffer(GL_ARRAY_BUFFER, vbo_uv)
    glBufferData(GL_ARRAY_BUFFER, uvs.nbytes, uvs, GL_STATIC_DRAW)
    glVertexAttribPointer(2, 2, GL_FLOAT, GL_FALSE, 0, ctypes.c_void_p(0))
    glEnableVertexAttribArray(2)

    # EBO: Índices
    ebo = glGenBuffers(1)
    glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ebo)
    glBufferData(GL_ELEMENT_ARRAY_BUFFER, indices.nbytes, indices, GL_STATIC_DRAW)

    glBindVertexArray(0)
    return vao, len(indices.flatten())

def main():
    window = WindowContext()
    # ACTIVAMOS PROFUNDIDAD 3D
    glEnable(GL_DEPTH_TEST) 
    
    shader = load_shaders(config.VERT_SHADER_PATH, config.FRAG_SHADER_PATH)
    
    # 1. Cargar Mallas y Datos (Instantáneo)
    vertices, normals, uvs, indices, alturas_crudas = load_terrain_data(config.TERRAIN_PATH)
    
    # 2. Construir la geometría en la GPU
    vao, index_count = build_terrain_mesh(vertices, normals, uvs, indices)
    
    # 3. Iniciar Termodinámica
    thermo_engine = Thermodynamics(alturas_crudas)
    h, w = alturas_crudas.shape
    temp_texture = DataTexture(w, h, thermo_engine.temperature)
    
    # Configurar Matrices de Cámara 3D (Row-Major)
    proj_mat = perspective(45.0, config.WINDOW_WIDTH/config.WINDOW_HEIGHT, 0.1, 100.0)
    
    view_mat = np.eye(4, dtype=np.float32)
    view_mat[1, 3] = -1.0 # Bajar el terreno (para que la cámara quede arriba)
    view_mat[2, 3] = -3.5 # Alejar el terreno 3.5 unidades en el eje Z
    
    # Inclinación inicial del mapa (rotación en X para verlo en perspectiva isométrica)
    model_mat = np.eye(4, dtype=np.float32)
    theta = math.radians(-55.0) # Inclinamos 55 grados
    model_mat[1, 1] = math.cos(theta)
    model_mat[1, 2] = -math.sin(theta)
    model_mat[2, 1] = math.sin(theta)
    model_mat[2, 2] = math.cos(theta)

    clock = pygame.time.Clock()
    running = True

    while running:
        dt = clock.tick(config.FPS) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
        new_temp_data = thermo_engine.update(dt)
        temp_texture.update_data(new_temp_data)
        
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
        glUseProgram(shader)
        
        # EL CAMBIO CLAVE: Cambiar GL_FALSE a GL_TRUE en las 3 matrices
        glUniformMatrix4fv(glGetUniformLocation(shader, "projection"), 1, GL_TRUE, proj_mat)
        glUniformMatrix4fv(glGetUniformLocation(shader, "view"), 1, GL_TRUE, view_mat)
        glUniformMatrix4fv(glGetUniformLocation(shader, "model"), 1, GL_TRUE, model_mat)
        
        temp_texture.bind(GL_TEXTURE0)
        glUniform1i(glGetUniformLocation(shader, "tempMap"), 0)
        
        glBindVertexArray(vao)
        glDrawElements(GL_TRIANGLES, index_count, GL_UNSIGNED_INT, None)
        glBindVertexArray(0)
        
        window.flip()

    window.close()

if __name__ == "__main__":
    main()