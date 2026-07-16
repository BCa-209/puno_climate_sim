import numpy as np
import scipy.ndimage

class Thermodynamics:
    def __init__(self, dem_data):
        self.dem_data = dem_data
        # Altura promedio del altiplano: 3812m. Gradiente térmico: -6.5°C por 1000m
        # Fórmula base simplificada: T = 15°C - ((Altitud - 3812) / 1000 * 6.5)
        self.temperature = 15.0 - ((self.dem_data - 3812.0) / 1000.0) * 6.5
        
        # Mapa de difusividad térmica (cuánto resiste cambiar de temperatura)
        # El agua (altitud 3812) retiene más calor que la tierra
        self.alpha = np.where(self.dem_data <= 3815, 0.05, 0.2).astype(np.float32)
        
    def update(self, dt):
        # Ecuación del calor (Laplaciano)
        # Calculamos cómo el calor fluye hacia los vecinos
        laplacian = scipy.ndimage.laplace(self.temperature)
        
        # Aplicamos el cambio de temperatura
        # d_temp = alpha * laplacian * dt
        delta_t = self.alpha * laplacian * (dt * 0.1) 
        self.temperature += delta_t
        
        # Perturbación térmica simulando el ciclo diurno (sol en el centro)
        center_x, center_y = self.temperature.shape[0]//2, self.temperature.shape[1]//2
        self.temperature[center_x-10:center_x+10, center_y-10:center_y+10] += 0.1
        
        return self.temperature.astype(np.float32)