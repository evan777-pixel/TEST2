import socket
import tensorflow as tf
import numpy as np
import cv2

# Red TCP hacia la Raspberry
RASPBERRY_IP = "10.42.0.154"
cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
cliente.connect((RASPBERRY_IP, 5000))

# Cargar Modelo
modelo = tf.keras.models.load_model("/home/ivan-choque/Escritorio/mejor_modelo_botellas.keras")
nombres_clases = ['coca', 'fanta', 'fondo', 'pepsi', 'salvietti']
# Diccionario para enviar solo 1 letra y hacer el UART súper rápido
letras = {'coca': 'c', 'fanta': 'f', 'pepsi': 'p', 'salvietti': 's', 'fondo': '0'}

cap = cv2.VideoCapture(0)

print("Cerebro IA iniciado. Transmitiendo a la Raspberry...")

while True:
    ret, frame = cap.read()
    img_resize = cv2.resize(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB), (128, 128))
    img_array = np.expand_dims(img_resize.astype('float32') / 255.0, 0)
    
    prediccion = modelo.predict(img_array, verbose=0)
    indice = np.argmax(prediccion[0])
    nombre = nombres_clases[indice]
    letra_a_enviar = letras[nombre]

    # Enviar la letra por Ethernet
    cliente.send(letra_a_enviar.encode())
    
    cv2.putText(frame, nombre.upper(), (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv2.imshow('Cerebro Maestro', frame)
    if cv2.waitKey(1) & 0xFF == ord('q'): break

cliente.close()
cap.release()
cv2.destroyAllWindows()