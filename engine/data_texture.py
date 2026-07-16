from OpenGL.GL import *
import numpy as np

class DataTexture:
    def __init__(self, width, height, data_array):
        self.width = width
        self.height = height
        self.texture_id = glGenTextures(1)
        self.update_data(data_array)
        
        # Configurar filtrado de textura
        glBindTexture(GL_TEXTURE_2D, self.texture_id)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)
        glBindTexture(GL_TEXTURE_2D, 0)

    def update_data(self, data_array):
        # Asegurar formato flotante de 32 bits
        data_float32 = np.ascontiguousarray(data_array, dtype=np.float32)
        
        glBindTexture(GL_TEXTURE_2D, self.texture_id)
        # Cargamos los datos como un único canal R (RED) flotante
        glTexImage2D(
            GL_TEXTURE_2D, 0, GL_R32F, 
            self.width, self.height, 0, 
            GL_RED, GL_FLOAT, data_float32
        )
        glBindTexture(GL_TEXTURE_2D, 0)

    def bind(self, texture_unit=GL_TEXTURE0):
        glActiveTexture(texture_unit)
        glBindTexture(GL_TEXTURE_2D, self.texture_id)